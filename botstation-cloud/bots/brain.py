"""The story writer. Asks the free AI on this PC (Ollama). If the AI is off, uses built-in stories."""
import json, random, urllib.request

PLACES = ["room", "park", "kitchen", "night", "beach"]
ACTIONS = ["crawl", "bounce", "wave", "spin", "sleep", "laugh"]
PROPS = ["ball", "balloon", "duck", "cake", "star", "teddy", "banana", "dog", "cat", "sock"]
BABIES = ["Milo", "Lulu", "Bobo", "Nino"]
TAGS = "#shorts #baby #cutebaby #funnybaby #cartoon"

PROMPT = """You write tiny funny cartoon stories about a baby for YouTube Shorts.
Write ONE new story. Baby name: {baby}. Main object: {prop}. Idea seed: {seed}.
Rules: sweet and funny, happy ending, nothing scary, no danger, no advice, simple English.
Do not reuse these old titles: {old}.
Answer with JSON only, in this exact shape:
{{"title": "max 6 words, makes people curious",
 "scenes": [{{"caption": "max 12 words", "place": "one of {places}", "action": "one of {actions}", "prop": "one of {props}"}}]}}
Exactly 6 scenes. Scene 1 is the hook. Scene 6 is the happy ending."""

WRONG = ["a hat", "a phone", "a tiny moon", "a new friend", "a snack", "a drum", "a pillow", "a rocket"]
TWISTS = ["It wobbles away!", "It makes a funny sound!", "It will not stay still!", "Uh oh... it rolled under the sofa!",
          "The dog wants it too!", "It is way too big to carry!", "It keeps bouncing back!"]
ENDS = ["{b} gives it a big hug. Best day ever!", "{b} shares it with everyone. So sweet!",
        "{b} falls asleep holding it. Goodnight!", "{b} laughs so hard the whole house smiles!"]


def template_story(rnd=random):
    b, p = rnd.choice(BABIES), rnd.choice(PROPS)
    place = rnd.choice(PLACES[:3] + ["beach"])
    caps = [f"Baby {b} found a {p}... and you won't believe what happens!",
            f"{b} thinks the {p} is {rnd.choice(WRONG)}!",
            rnd.choice(TWISTS),
            f"{b} tries again... and again... and again!",
            f"Wait! {b} has a clever idea!",
            rnd.choice(ENDS).format(b=b)]
    acts = ["wave", "crawl", "spin", "bounce", "laugh", rnd.choice(["sleep", "laugh", "wave"])]
    scenes = [{"caption": c, "place": place, "action": a, "prop": p} for c, a in zip(caps, acts)]
    if acts[-1] == "sleep":
        scenes[-1]["place"] = "night"
    return {"title": f"Baby {b} and the {p}", "baby": b, "scenes": scenes}


def clean(data, baby):
    scenes = []
    for s in (data.get("scenes") or [])[:6]:
        cap = " ".join(str(s.get("caption", "")).split())[:110]
        if not cap:
            continue
        scenes.append({"caption": cap,
                       "place": s.get("place") if s.get("place") in PLACES else "room",
                       "action": s.get("action") if s.get("action") in ACTIONS else "bounce",
                       "prop": s.get("prop") if s.get("prop") in PROPS else "ball"})
    title = " ".join(str(data.get("title", "")).split())[:60]
    if len(scenes) < 4 or not title:
        raise ValueError("story not usable")
    return {"title": title, "baby": baby, "scenes": scenes}


def ai_story(model, old_titles, rnd=random):
    baby = rnd.choice(BABIES)
    prompt = PROMPT.format(baby=baby, prop=rnd.choice(PROPS), seed=rnd.randint(1, 99999),
                           old=", ".join(old_titles[-20:]) or "none",
                           places=PLACES, actions=ACTIONS, props=PROPS)
    body = json.dumps({"model": model, "prompt": prompt, "format": "json", "stream": False,
                       "options": {"temperature": 1.0}}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return clean(json.loads(json.loads(r.read())["response"]), baby)


def get_story(model, old_titles, log=print):
    try:
        s = ai_story(model, old_titles)
        if s["title"] not in old_titles:
            log("Story written by the PC AI: " + s["title"])
            return s
    except Exception as e:
        log(f"PC AI not available ({e}); using a built-in story.")
    for _ in range(50):
        s = template_story()
        if s["title"] not in old_titles[-30:]:
            break
    log("Built-in story: " + s["title"])
    return s
