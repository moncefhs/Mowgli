"""One bot run: write a story -> make the video -> post it. Runs by itself from Windows Task Scheduler."""
import datetime, json, os, sys, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import brain, make_video, post

VIDEOS = os.path.join(ROOT, "Videos")
NOT_POSTED = os.path.join(ROOT, "Videos - NOT POSTED")
LOG = os.path.join(ROOT, "bot_log.txt")
HISTORY = os.path.join(ROOT, "history.json")


def log(msg):
    line = f"{datetime.datetime.now():%Y-%m-%d %H:%M}  {msg}"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    try:
        print(line)
    except Exception:
        pass


def read(path, default):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f) if path.endswith(".json") else f.read().strip()
    except Exception:
        return default


def main():
    os.makedirs(VIDEOS, exist_ok=True)
    cfg = read(os.path.join(ROOT, "config.json"), {})
    old = read(HISTORY, [])
    story = brain.get_story(cfg.get("model", "llama3.2:3b"), old, log)
    name = f"{datetime.datetime.now():%Y-%m-%d_%H%M}_" + "".join(c for c in story["title"] if c.isalnum() or c == " ").strip().replace(" ", "_")
    path = os.path.join(VIDEOS, name + ".mp4")
    make_video.make(story, path)
    log("Video made: " + path)
    old.append(story["title"])
    with open(HISTORY, "w", encoding="utf-8") as f:
        json.dump(old[-300:], f)
    title = story["title"][:80] + " #shorts"
    desc = story["scenes"][0]["caption"] + "\nNew funny baby cartoon every day!\n" + brain.TAGS
    key = (os.environ.get("BUFFER_KEY") or "").strip() or read(os.path.join(ROOT, "buffer_key.txt"), "")
    if "--no-post" in sys.argv:
        log("Test run: not posted.")
        return
    try:
        if not key:
            raise RuntimeError("No Buffer key found. Add the BUFFER_KEY secret (cloud) or save the key in BotStation Settings (PC).")
        log(post.post_short(key, path, title, desc))
    except Exception as e:
        os.makedirs(NOT_POSTED, exist_ok=True)
        os.replace(path, os.path.join(NOT_POSTED, os.path.basename(path)))
        with open(os.path.join(NOT_POSTED, name + ".txt"), "w", encoding="utf-8") as f:
            f.write(title + "\n\n" + desc)
        log(f"NOT POSTED: {e}  (video kept in 'Videos - NOT POSTED', you can upload it by hand)")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log("BOT CRASHED: " + traceback.format_exc()[-600:])
