"""Makes one animated baby Short (9:16) from a story. No internet, no AI needed."""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 30
SCENE_SEC, END_SEC = 5, 3
PLACES = ["room", "park", "kitchen", "night", "beach"]
ACTIONS = ["crawl", "bounce", "wave", "spin", "sleep", "laugh"]
PROPS = ["ball", "balloon", "duck", "cake", "star", "teddy", "banana", "dog", "cat", "sock"]
BABIES = {"Milo": (90, 170, 255), "Lulu": (255, 130, 180), "Bobo": (255, 200, 60), "Nino": (110, 210, 140)}
SKIN = (255, 220, 190)
DARK = (50, 40, 60)


def font(size):
    for p in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def gradient(top, bottom):
    a = np.linspace(0, 1, H)[:, None, None]
    img = (np.array(top) * (1 - a) + np.array(bottom) * a).astype(np.uint8)
    return Image.fromarray(np.repeat(img, W, axis=1))


def background(place, t):
    if place == "park":
        im = gradient((120, 200, 255), (200, 240, 255)); d = ImageDraw.Draw(im)
        d.ellipse((540, 90, 660, 210), fill=(255, 225, 90))
        for i, cx in enumerate((120, 380, 620)):
            x = (cx + t * 12 * (i + 1)) % (W + 200) - 100
            d.ellipse((x - 70, 260 + i * 50, x + 70, 320 + i * 50), fill=(255, 255, 255))
        d.ellipse((-200, 820, 500, 1400), fill=(110, 200, 110))
        d.ellipse((250, 860, 950, 1400), fill=(90, 185, 100))
        d.rectangle((0, 1000, W, H), fill=(100, 195, 105))
    elif place == "kitchen":
        im = gradient((255, 240, 210), (255, 225, 185)); d = ImageDraw.Draw(im)
        for x in range(0, W, 120):
            for y in range(940, H, 120):
                c = (240, 240, 240) if (x // 120 + y // 120) % 2 else (200, 225, 235)
                d.rectangle((x, y, x + 120, y + 120), fill=c)
        d.rounded_rectangle((60, 380, 660, 520), 20, fill=(180, 130, 90))
        d.rounded_rectangle((90, 250, 250, 380), 16, fill=(250, 250, 255), outline=DARK, width=4)
    elif place == "night":
        im = gradient((25, 25, 70), (70, 60, 130)); d = ImageDraw.Draw(im)
        rnd = random.Random(7)
        for _ in range(45):
            x, y = rnd.randint(0, W), rnd.randint(0, 800)
            r = 2 + 2 * (0.5 + 0.5 * math.sin(t * 3 + x))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 210))
        d.ellipse((500, 110, 640, 250), fill=(255, 245, 190))
        d.ellipse((540, 95, 670, 225), fill=(32, 30, 80))
        d.rectangle((0, 1000, W, H), fill=(60, 50, 110))
    elif place == "beach":
        im = gradient((110, 200, 255), (190, 235, 255)); d = ImageDraw.Draw(im)
        d.ellipse((70, 100, 200, 230), fill=(255, 225, 90))
        d.rectangle((0, 760, W, 1000), fill=(60, 160, 230))
        for x in range(-60, W + 60, 60):
            y = 760 + 8 * math.sin(t * 2 + x / 40)
            d.ellipse((x, y - 18, x + 70, y + 18), fill=(235, 250, 255))
        d.rectangle((0, 1000, W, H), fill=(250, 225, 160))
    else:
        im = gradient((255, 225, 235), (255, 240, 220)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((420, 200, 640, 460), 18, fill=(170, 220, 255), outline=(255, 255, 255), width=10)
        d.line((530, 200, 530, 460), fill=(255, 255, 255), width=8)
        d.line((420, 330, 640, 330), fill=(255, 255, 255), width=8)
        d.rectangle((0, 1000, W, H), fill=(235, 190, 150))
        d.rounded_rectangle((60, 1010, 660, 1240), 60, fill=(250, 170, 190))
    return im


def draw_prop(d, kind, x, y, t):
    w = 8 * math.sin(t * 4)
    if kind == "ball":
        d.ellipse((x - 55, y - 55 + w, x + 55, y + 55 + w), fill=(255, 90, 90), outline=DARK, width=4)
        d.arc((x - 55, y - 55 + w, x + 55, y + 55 + w), 200, 340, fill=(255, 255, 255), width=10)
    elif kind == "balloon":
        y2 = y - 120 + w * 2
        d.line((x, y2 + 70, x + w, y + 60), fill=DARK, width=3)
        d.ellipse((x - 55, y2 - 70, x + 55, y2 + 70), fill=(255, 110, 200), outline=DARK, width=4)
    elif kind == "duck":
        d.ellipse((x - 60, y - 30, x + 60, y + 50), fill=(255, 215, 60), outline=DARK, width=4)
        d.ellipse((x + 10, y - 80 + w / 2, x + 80, y - 10 + w / 2), fill=(255, 215, 60), outline=DARK, width=4)
        d.polygon([(x + 78, y - 50), (x + 110, y - 42), (x + 78, y - 30)], fill=(255, 140, 40))
        d.ellipse((x + 48, y - 60, x + 58, y - 50), fill=DARK)
    elif kind == "cake":
        d.rounded_rectangle((x - 70, y - 20, x + 70, y + 55), 12, fill=(255, 190, 210), outline=DARK, width=4)
        d.rounded_rectangle((x - 70, y - 35, x + 70, y - 5), 12, fill=(255, 255, 255), outline=DARK, width=4)
        d.rectangle((x - 5, y - 75, x + 5, y - 35), fill=(120, 180, 255))
        d.ellipse((x - 10, y - 100 + w / 3, x + 10, y - 72 + w / 3), fill=(255, 190, 40))
    elif kind == "star":
        pts = []
        for i in range(10):
            r = 65 if i % 2 == 0 else 28
            a = t * 2 + i * math.pi / 5
            pts.append((x + r * math.cos(a), y + r * math.sin(a)))
        d.polygon(pts, fill=(255, 225, 70), outline=DARK)
    elif kind == "banana":
        d.arc((x - 80, y - 90 + w, x + 80, y + 50 + w), 20, 160, fill=(255, 220, 50), width=34)
    elif kind == "sock":
        d.rounded_rectangle((x - 25, y - 70 + w, x + 25, y + 20 + w), 14, fill=(120, 200, 255), outline=DARK, width=4)
        d.rounded_rectangle((x - 25, y - 5 + w, x + 65, y + 40 + w), 20, fill=(120, 200, 255), outline=DARK, width=4)
    else:  # teddy, dog, cat share a body
        col = {"teddy": (190, 130, 80), "dog": (220, 170, 110), "cat": (150, 150, 165)}[kind]
        d.ellipse((x - 50, y - 10, x + 50, y + 70), fill=col, outline=DARK, width=4)
        hy = y - 60 + w / 2
        if kind == "cat":
            d.polygon([(x - 45, hy - 20), (x - 30, hy - 70), (x - 5, hy - 35)], fill=col, outline=DARK)
            d.polygon([(x + 45, hy - 20), (x + 30, hy - 70), (x + 5, hy - 35)], fill=col, outline=DARK)
        elif kind == "dog":
            d.ellipse((x - 70, hy - 30, x - 35, hy + 40), fill=(150, 100, 60), outline=DARK, width=3)
            d.ellipse((x + 35, hy - 30, x + 70, hy + 40), fill=(150, 100, 60), outline=DARK, width=3)
        else:
            d.ellipse((x - 60, hy - 60, x - 25, hy - 25), fill=col, outline=DARK, width=3)
            d.ellipse((x + 25, hy - 60, x + 60, hy - 25), fill=col, outline=DARK, width=3)
        d.ellipse((x - 48, hy - 45, x + 48, hy + 45), fill=col, outline=DARK, width=4)
        d.ellipse((x - 24, hy - 12, x - 10, hy + 2), fill=DARK)
        d.ellipse((x + 10, hy - 12, x + 24, hy + 2), fill=DARK)
        d.ellipse((x - 8, hy + 8, x + 8, hy + 20), fill=DARK)


def draw_baby(d, color, action, t, st):
    """st = seconds since scene start."""
    x, y = 300, 800
    sx = sy = 1.0
    mood, eyes_closed, arm = "smile", False, 0.0
    if action == "crawl":
        x = 120 + (st / SCENE_SEC) * 330; y += 10 * math.sin(t * 10)
    elif action == "bounce":
        b = abs(math.sin(t * 5)); y -= 150 * b; sy = 1 + 0.08 * b; sx = 1 - 0.05 * b; mood = "open"
    elif action == "wave":
        arm = math.sin(t * 9); y += 5 * math.sin(t * 3)
    elif action == "spin":
        sx = 0.55 + 0.45 * abs(math.cos(t * 4)); x += 40 * math.sin(t * 4); mood = "open"
    elif action == "sleep":
        eyes_closed = True; sy = 1 + 0.03 * math.sin(t * 2); mood = "o"
    elif action == "laugh":
        x += 8 * math.sin(t * 30); y += 6 * math.sin(t * 22); mood = "open"
    blink = eyes_closed or (t % 3.2) < 0.12
    R = 115
    bw, bh = 105 * sx, 120 * sy
    # legs + body
    for s in (-1, 1):
        k = 14 * math.sin(t * 10 + s) if action == "crawl" else 0
        d.ellipse((x + s * 55 - 32, y + 95 + k, x + s * 55 + 32, y + 150 + k), fill=SKIN, outline=DARK, width=4)
    d.rounded_rectangle((x - bw, y - 20, x + bw, y + bh), 60, fill=color, outline=DARK, width=5)
    # arms
    d.ellipse((x - bw - 40, y + 5, x - bw + 20, y + 65), fill=SKIN, outline=DARK, width=4)
    ay = y + 5 - (95 + 30 * arm if action == "wave" else 0)
    ax = x + bw - 20 + (25 * arm if action == "wave" else 0)
    d.ellipse((ax, ay, ax + 60, ay + 60), fill=SKIN, outline=DARK, width=4)
    # head
    hx, hy = x, y - 115 * sy
    rx, ry = R * sx, R * sy
    d.ellipse((hx - rx, hy - ry, hx + rx, hy + ry), fill=SKIN, outline=DARK, width=5)
    d.arc((hx - 22, hy - ry - 26, hx + 22, hy - ry + 22), 150, 420, fill=DARK, width=6)
    for s in (-1, 1):
        ex = hx + s * 42 * sx
        if blink:
            d.arc((ex - 20, hy - 14, ex + 20, hy + 14), 0, 180, fill=DARK, width=6)
        else:
            d.ellipse((ex - 22, hy - 30, ex + 22, hy + 18), fill=(255, 255, 255), outline=DARK, width=4)
            d.ellipse((ex - 12, hy - 16, ex + 12, hy + 12), fill=DARK)
            d.ellipse((ex - 2, hy - 12, ex + 7, hy - 3), fill=(255, 255, 255))
        d.ellipse((ex - 22 + s * 22, hy + 28, ex + 22 + s * 22, hy + 54), fill=(255, 170, 170))
    if mood == "open":
        d.pieslice((hx - 30, hy + 20, hx + 30, hy + 80), 0, 180, fill=(190, 60, 80), outline=DARK, width=4)
    elif mood == "o":
        d.ellipse((hx - 10, hy + 42, hx + 10, hy + 62), fill=(190, 60, 80), outline=DARK, width=3)
    else:
        d.arc((hx - 28, hy + 22, hx + 28, hy + 66), 20, 160, fill=DARK, width=6)
    if action == "sleep":
        f = font(60)
        for i in range(3):
            p = (t * 0.6 + i / 3) % 1
            d.text((hx + 110 + 60 * p, hy - 120 - 160 * p), "Z", font=f, fill=(255, 255, 255))


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= maxw:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def caption(d, text, st, y0=1010, size=54, bg=(255, 255, 255), fg=DARK):
    f = font(size)
    while True:
        lines = wrap(d, text, f, W - 120)
        if len(lines) <= 4 or size <= 34:
            break
        size -= 4; f = font(size)
    lh = size + 14
    bh = lh * len(lines) + 40
    pop = min(1.0, st / 0.25)
    y = y0 + (1 - pop) * 60
    d.rounded_rectangle((40, y, W - 40, y + bh), 32, fill=bg, outline=DARK, width=5)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y + 20 + i * lh), ln, font=f, fill=fg)


def sparkles(d, st):
    if st < 0.5:
        rnd = random.Random(int(st * 1000) // 100)
        for _ in range(14):
            x, y, r = rnd.randint(40, W - 40), rnd.randint(150, 950), rnd.randint(6, 16)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 220))


def music(total_sec, n_scenes, path, seed):
    sr = 22050
    n = int(total_sec * sr)
    out = np.zeros(n, dtype=np.float32)
    rnd = random.Random(seed)
    scale = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3]
    beat = 0.3
    tt = np.arange(int(beat * sr * 1.6)) / sr
    env = np.exp(-tt * 6)
    i = 0
    while i * beat < total_sec:
        f = rnd.choice(scale)
        note = 0.22 * np.sin(2 * math.pi * f * tt) * env
        if i % 4 == 0:
            note += 0.2 * np.sin(2 * math.pi * (f / 2) * tt) * env
        s = int(i * beat * sr)
        e = min(n, s + len(note))
        out[s:e] += note[: e - s]
        i += 1
    for k in range(n_scenes + 1):  # pop sound at each scene change
        s = int(k * SCENE_SEC * sr)
        pt = np.arange(int(0.18 * sr)) / sr
        pop = 0.5 * np.sin(2 * math.pi * (500 + 2500 * pt) * pt) * np.exp(-pt * 25)
        e = min(n, s + len(pop))
        if s < n:
            out[s:e] += pop[: e - s]
    out = np.clip(out, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 32000).astype(np.int16).tobytes())


def make(story, out_path):
    scenes = story["scenes"]
    color = BABIES.get(story.get("baby"), (90, 170, 255))
    total = len(scenes) * SCENE_SEC + END_SEC
    wav = out_path + ".wav"
    music(total, len(scenes), wav, hash(story["title"]) & 0xFFFF)
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        t = fi / FPS
        si = int(t // SCENE_SEC)
        if si < len(scenes):
            sc, st = scenes[si], t - si * SCENE_SEC
            im = background(sc["place"], t)
            d = ImageDraw.Draw(im)
            draw_prop(d, sc["prop"], 560, 860, t)
            draw_baby(d, color, sc["action"], t, st)
            sparkles(d, st)
            if si == 0 and st < 2.2:
                caption(d, story["title"].upper(), st, y0=150, size=64, bg=(255, 225, 70))
            caption(d, sc["caption"], st)
        else:
            st = t - len(scenes) * SCENE_SEC
            im = background("night", t)
            d = ImageDraw.Draw(im)
            draw_baby(d, color, "wave", t, st)
            caption(d, "Follow for more baby fun!", st, y0=300, size=64, bg=(255, 225, 70))
            caption(d, "Which baby is your favorite?", st)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    os.remove(wav)
    if p.returncode != 0 or not os.path.exists(out_path):
        raise RuntimeError("ffmpeg failed")
    return out_path


if __name__ == "__main__":
    import brain
    s = brain.template_story(random.Random(1))
    print(make(s, sys.argv[1] if len(sys.argv) > 1 else "test.mp4"))
