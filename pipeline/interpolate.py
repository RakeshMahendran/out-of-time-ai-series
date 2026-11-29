"""Module 5: smoother motion. RIFE (MIT) doubles the frame rate of each clip, 16 -> 32 fps.

    python interpolate.py shots/ep01_opening_test.json
Reads outputs/<name>/clips/shotNN.mp4, writes outputs/<name>/clips32/shotNN.mp4.
"""
import argparse, copy, json, tempfile, time
from pathlib import Path
import comfy
from make_clips import encode_mp4

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("shotlist"); ap.add_argument("--only", type=int, nargs="*")
    a = ap.parse_args()
    shotlist = json.loads(Path(a.shotlist).read_text())
    root = Path(__file__).parent / "outputs" / Path(a.shotlist).stem
    out = root / "clips32"; out.mkdir(parents=True, exist_ok=True)
    base = comfy.load_workflow("interpolate_rife.json")
    for shot in shotlist["shots"]:
        sid = shot["id"]
        if a.only and sid not in a.only: continue
        wf = copy.deepcopy(base)
        wf["1"]["inputs"]["file"] = comfy.upload_image(root / "clips" / f"shot{sid:02d}.mp4")
        wf["4"]["inputs"]["filename_prefix"] = f"pipeline/{shotlist['episode']}/rife{sid:02d}/f"
        t = time.time(); imgs = comfy.run(wf, poll=3)
        with tempfile.TemporaryDirectory() as tmp:
            frames = [comfy.download(im, Path(tmp) / f"{i:04d}.png") for i, im in enumerate(imgs)]
            encode_mp4(frames, out / f"shot{sid:02d}.mp4", fps=32)
        print(f"shot {sid}: {len(imgs)} frames in {time.time()-t:.0f}s", flush=True)

if __name__ == "__main__":
    main()
