"""Stage 2: approved keyframes -> 5-second clips (Wan 2.2 I2V, 4-step LoRA, via ComfyUI).

    python make_clips.py shots/ep01_opening_test.json
Reads outputs/<name>/keyframes/picks.json ({"<shot id>": <seed>, ...}), written at the
keyframe checkpoint. Writes outputs/<name>/clips/shotNN.mp4 and a manifest.
"""
import argparse
import copy
import json
import tempfile
import time
from pathlib import Path

import av
from PIL import Image

import comfy

# Node ids in i2v_wan_4step.json
IMAGE_NODE, MOTION_NODE, SIZE_NODE, SAMPLERS, SAVE_NODE = "9", "6", "10", ("11", "12"), "14"
FPS = 16  # Wan 2.2 A14B native frame rate; 81 frames = ~5 s


def encode_mp4(frames: list[Path], dest: Path, fps: int = FPS, crf: int = 12) -> None:
    first = Image.open(frames[0])
    with av.open(str(dest), "w") as c:
        s = c.add_stream("libx264", rate=fps)
        s.width, s.height = first.size
        s.pix_fmt = "yuv420p"
        s.options = {"crf": str(crf)}
        for f in frames:
            for p in s.encode(av.VideoFrame.from_image(Image.open(f).convert("RGB"))):
                c.mux(p)
        for p in s.encode():
            c.mux(p)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("shotlist")
    ap.add_argument("--only", type=int, nargs="*")
    ap.add_argument("--seed", type=int, default=42, help="noise seed for the video sampler")
    ap.add_argument("--size", default="1280x720")
    args = ap.parse_args()

    shotlist = json.loads(Path(args.shotlist).read_text())
    root = Path(__file__).parent / "outputs" / Path(args.shotlist).stem
    picks = json.loads((root / "keyframes" / "picks.json").read_text())
    out = root / "clips"
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    base = comfy.load_workflow("i2v_wan_4step.json")
    w, h = map(int, args.size.split("x"))

    for shot in shotlist["shots"]:
        sid = shot["id"]
        if args.only and sid not in args.only:
            continue
        key_seed = picks[str(sid)]
        keyframe = root / "keyframes" / f"shot{sid:02d}_seed{key_seed}.png"
        wf = copy.deepcopy(base)
        wf[IMAGE_NODE]["inputs"]["image"] = comfy.upload_image(keyframe)
        wf[MOTION_NODE]["inputs"]["text"] = shot["motion"]
        wf[SIZE_NODE]["inputs"].update(width=w, height=h)
        for n in SAMPLERS:
            wf[n]["inputs"]["noise_seed"] = args.seed
        wf[SAVE_NODE]["inputs"]["filename_prefix"] = f"pipeline/{shotlist['episode']}/clip{sid:02d}/f"
        t = time.time()
        imgs = comfy.run(wf, poll=5)
        with tempfile.TemporaryDirectory() as tmp:
            frames = [comfy.download(img, Path(tmp) / f"{i:04d}.png") for i, img in enumerate(imgs)]
            dest = out / f"shot{sid:02d}.mp4"
            encode_mp4(frames, dest)
        secs = time.time() - t
        print(f"shot {sid}: {len(imgs)} frames in {secs:.0f}s -> {dest.name}", flush=True)
        manifest[str(sid)] = {"keyframe": keyframe.name, "keyframe_seed": key_seed, "motion": shot["motion"],
                              "video_seed": args.seed, "size": args.size, "steps": 4, "lora": "lightx2v 4-step",
                              "seconds": round(secs), "created": time.strftime("%Y-%m-%d %H:%M:%S")}
        manifest_path.write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
