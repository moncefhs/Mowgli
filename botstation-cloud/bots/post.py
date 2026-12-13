"""Posts a video to YouTube through Buffer, using the key saved on this PC."""
import base64, json, os, urllib.request, urllib.error

API = "https://api.buffer.com"
UPLOAD = "https://uploads.buffer.com/uploads"


def _req(url, data, headers, timeout=600):
    req = urllib.request.Request(url, data, headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def gql(key, query, variables=None):
    code, text = _req(API, json.dumps({"query": query, "variables": variables or {}}).encode(),
                      {"Content-Type": "application/json", "Authorization": "Bearer " + key}, 120)
    if code != 200:
        raise RuntimeError(f"Buffer said {code}: {text[:300]}")
    data = json.loads(text)
    if data.get("errors"):
        raise RuntimeError("Buffer error: " + json.dumps(data["errors"])[:300])
    return data["data"]


def find_channel(key, service="youtube"):
    orgs = gql(key, "{ account { organizations { id } } }")["account"]["organizations"]
    seen = []
    for o in orgs:
        chans = gql(key, "query($i: ChannelsInput!){ channels(input:$i){ id name service } }",
                    {"i": {"organizationId": o["id"]}})["channels"]
        for c in chans:
            seen.append(f'{c["service"]}:{c["name"]}')
            if str(c["service"]).lower() == service:
                return o["id"], c["id"], c["name"]
    raise RuntimeError(f"No {service} channel in this Buffer account. Channels found: {seen or 'none'}. "
                       "Add your YouTube channel in Buffer, or use the key of the Buffer account that has it.")


def upload(key, org_id, path):
    b64 = lambda s: base64.b64encode(s.encode()).decode()
    with open(path, "rb") as f:
        body = f.read()
    code, text = _req(UPLOAD, body, {
        "Authorization": "Bearer " + key, "Tus-Resumable": "1.0.0",
        "Content-Type": "application/offset+octet-stream", "Upload-Length": str(len(body)),
        "Upload-Metadata": f"filename {b64(os.path.basename(path))},organizationId {b64(org_id)}"})
    if code != 201:
        raise RuntimeError(f"Upload failed {code}: {text[:300]}")
    return json.loads(text)["id"]


def post_short(key, path, title, description):
    org_id, channel_id, name = find_channel(key)
    asset_id = upload(key, org_id, path)
    q = """mutation($input: CreatePostInput!){ createPost(input:$input){
        ... on PostActionSuccess { post { id } }
        ... on MutationError { message } } }"""
    inp = {"text": description, "channelId": channel_id, "schedulingType": "automatic", "mode": "shareNow",
           "assets": [{"video": {"id": asset_id}}],
           "metadata": {"youtube": {"title": title[:95], "categoryId": "1", "privacy": "public", "type": "short"}}}
    res = gql(key, q, {"input": inp})["createPost"]
    if res.get("message"):
        raise RuntimeError("Buffer refused the post: " + res["message"])
    return f'Posted to YouTube channel "{name}" (post {res["post"]["id"]})'
