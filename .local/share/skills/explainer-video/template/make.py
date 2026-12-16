"""Build pipeline (run from the project root with .venv/bin/python):
  make.py render [s01 s02 ...]   transparent Manim renders (all scenes without args)
  make.py post   [s01 ...]       composite onto the background
  make.py stills s01 t1 t2 ...   single frames for review
  make.py final                  mux narration, loudness -16 LUFS, concat, size cap -> OUTPUT
  make.py slides                 manim-slides deck from deck/deck.py -> out/deck.html (one file)
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
BIN = os.path.join(ROOT, ".venv", "bin")
PY = os.path.join(BIN, "python")
import script  # noqa: E402
from engine.fmt import FPS, H, W  # noqa: E402
from engine.style import LEAD  # noqa: E402

NAMES = [n for n, _ in script.SCENES]
JOBS = int(os.environ.get("EV_JOBS", max(1, min(2, (os.cpu_count() or 2) // 2))))
NOISE = ("SyntaxWarning", "re.match", "Manim Community", "support transparency", "Output format")


def full(short):
    try:
        return next(n for n in NAMES if n.startswith(short))
    except StopIteration:
        sys.exit(f"no scene starting with {short!r} in script.SCENES")


def render(short):
    n = full(short)
    cls = "S" + n[1:3]
    r = subprocess.run([os.path.join(BIN, "manim"), "render", "-t", "--format", "mov", "-r", f"{W},{H}",
                        "--fps", str(FPS), "--disable_caching", "-v", "ERROR", "--progress_bar", "none",
                        "--media_dir", os.path.join(ROOT, "media", n), "-o", n,
                        os.path.join(ROOT, "scenes", n[:3] + ".py"), cls],
                       capture_output=True, text=True, cwd=ROOT)
    out = "\n".join(ln for ln in (r.stdout + r.stderr).splitlines() if ln.strip() and not any(k in ln for k in NOISE))
    print(f"[render {n}] rc={r.returncode}\n{out[-3000:]}" if out or r.returncode else f"[render {n}] ok", flush=True)
    return r.returncode


def post(short):
    n = full(short)
    r = subprocess.run([PY, os.path.join(ROOT, "engine", "post.py"), n], capture_output=True, text=True, cwd=ROOT)
    print((r.stdout + r.stderr).strip(), flush=True)
    return r.returncode


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def final():
    parts = []
    for n in NAMES:
        mp = os.path.join(ROOT, "out", n + ".meta.json")
        v = os.path.join(ROOT, "out", n + ".mp4")
        if not (os.path.exists(mp) and os.path.exists(v)):
            sys.exit(f"{n}: missing render or composite; run render and post first")
        with open(mp) as f:
            meta = json.load(f)
        a = os.path.join(ROOT, "audio", n + ".wav")
        o = os.path.join(ROOT, "out", n + ".av.mp4")
        if not os.path.exists(a):  # silent scene: one second of silence, padded to the scene length below
            a = os.path.join(ROOT, "out", "silence.wav")
            ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "1", a)
        ff("-i", v, "-i", a, "-filter_complex", f"[1:a]adelay={int(LEAD * 1000)}:all=1,apad[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{meta['duration']:.3f}", o)
        parts.append(o)
    lst = os.path.join(ROOT, "out", "concat.txt")
    with open(lst, "w") as f:
        f.write("".join(f"file '{p}'\n" for p in parts))
    dst = os.path.join(ROOT, getattr(script, "OUTPUT", "video.mp4"))
    master = os.path.join(ROOT, "out", "master.mp4")
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
       "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", master)
    cap = getattr(script, "MAX_MB", None)
    if not cap or os.path.getsize(master) <= cap * 1e6:
        os.replace(master, dst)
    else:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", master],
                                   capture_output=True, text=True, check=True).stdout)
        vk = int(cap * 8000 * 0.97 / dur - 128)
        enc = ["-i", master, "-c:v", "libx264", "-b:v", f"{vk}k", "-preset", "slow", "-pix_fmt", "yuv420p",
               "-passlogfile", os.path.join(ROOT, "out", "x264pass")]
        ff(*enc, "-pass", "1", "-an", "-f", "null", os.devnull)
        ff(*enc, "-pass", "2", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", dst)
        print(f"master {os.path.getsize(master) / 1e6:.0f} MB kept at {master}")
    narration = getattr(script, "NARRATION", "none")
    with open(os.path.splitext(dst)[0] + ".json", "w") as f:  # delivery note for the publisher
        json.dump({"file": os.path.basename(dst), "format": getattr(script, "FORMAT", "16:9"),
                   "language": getattr(script, "LANG", "de"), "narration": narration,
                   "synthetic_voice": narration == "elevenlabs",
                   "voice": getattr(script, "VOICE", ""), "scenes": NAMES}, f, ensure_ascii=False, indent=2)
    print(dst, f"{os.path.getsize(dst) / 1e6:.1f} MB")


def slides():
    deck = os.path.join(ROOT, "deck", "deck.py")
    cls = getattr(script, "SLIDES", "Deck")
    subprocess.run([os.path.join(BIN, "manim-slides"), "render", "--progress_bar", "none", "-v", "ERROR",
                    "--media_dir", os.path.join(ROOT, "media", "slides"), deck, cls], check=True, cwd=ROOT)
    dst = os.path.join(ROOT, "out", "deck.html")
    subprocess.run([os.path.join(BIN, "manim-slides"), "convert", "--one-file", cls, dst], check=True, cwd=ROOT)
    print(dst, f"{os.path.getsize(dst) / 1e6:.1f} MB")


def run_all(fn, args):
    with ThreadPoolExecutor(JOBS) as ex:
        rcs = list(ex.map(fn, args or [n[:3] for n in NAMES]))
    if any(rcs):
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "render":
        run_all(render, args)
    elif cmd == "post":
        run_all(post, args)
    elif cmd == "stills":
        subprocess.run([PY, os.path.join(ROOT, "engine", "post.py"), full(args[0]), "--still", *args[1:]], cwd=ROOT, check=True)
    elif cmd == "final":
        final()
    elif cmd == "slides":
        slides()
    else:
        sys.exit(__doc__)
