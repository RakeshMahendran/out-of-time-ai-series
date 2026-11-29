"""Stage 1: shot list -> keyframes (FLUX via ComfyUI).

Generates N seed options per shot, saves them plus a contact sheet, and writes a
manifest (prompts + seeds) so every image can be reproduced later.

    python make_keyframes.py shots/ep01_opening_test.json --seeds 3
Then review outputs/<name>/keyframes/contact_sheet.jpg and write picks.json
({"1": 42, "2": 7, ...}) -- the human checkpoint before animation.
"""
import argparse
import copy
import json
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import comfy

SEEDS = [42, 7, 123, 2024, 31337, 99999]
# Node ids in keyframe_flux.json (see learning/notes/01.md)
PROMPT_NODE, SAMPLER_NODE, LATENT_NODE, SAVE_NODE = "3", "7", "6", "10"


def build_prompt(shotlist: dict, shot: dict) -> str:
    text = shot["keyframe"].replace("{kavin}", shotlist["kavin"])
    return f"{text}, {shotlist['style'][shot['era']]}"


def contact_sheet(rows: list[tuple[int, list[tuple[int, Path]]]], dest: Path) -> None:
    W, H = 480, 270
    cols = max(len(r[1]) for r in rows)
    sheet = Image.new("RGB", (W * cols, H * len(rows)), "white")
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    for r, (shot_id, opts) in enumerate(rows):
        for c, (seed, path) in enumerate(opts):
            im = Image.open(path).convert("RGB").resize((W, H))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 260, 32], fill="black")
            d.text((8, 4), f"shot {shot_id}  seed {seed}", font=font, fill="white")
            sheet.paste(im, (c * W, r * H))
    sheet.save(dest, quality=88)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("shotlist")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--steps", type=int, default=None, help="override the workflow default")
    ap.add_argument("--only", type=int, nargs="*", help="shot ids to (re)generate")
    args = ap.parse_args()

    shotlist = json.loads(Path(args.shotlist).read_text())
    out = Path(__file__).parent / "outputs" / Path(args.shotlist).stem / "keyframes"
    out.mkdir(parents=True, exist_ok=True)
    base = comfy.load_workflow(shotlist.get("keyframe_workflow", "keyframe_flux.json"))
    lora = shotlist.get("lora")
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}

    rows = []
    for shot in shotlist["shots"]:
        if args.only and shot["id"] not in args.only:
            continue
        prompt = build_prompt(shotlist, shot)
        opts = []
        for seed in SEEDS[: args.seeds]:
            wf = copy.deepcopy(base)
            if lora and shot["id"] in lora["shots"]:  # character LoRA between the model loader and the sampler path
                wf["20"] = {"class_type": "LoraLoaderModelOnly",
                            "inputs": {"model": ["1", 0], "lora_name": lora["file"], "strength_model": lora["strength"]}}
                for node in wf.values():
                    for k, v in node["inputs"].items():
                        if v == ["1", 0] and node is not wf["20"]:
                            node["inputs"][k] = ["20", 0]
            wf[PROMPT_NODE]["inputs"]["text"] = prompt
            wf[SAMPLER_NODE]["inputs"]["seed"] = seed
            if args.steps: wf[SAMPLER_NODE]["inputs"]["steps"] = args.steps
            wf[SAVE_NODE]["inputs"]["filename_prefix"] = f"pipeline/{shotlist['episode']}/shot{shot['id']:02d}_seed{seed}"
            t = time.time()
            img = comfy.run(wf)[0]
            path = comfy.download(img, out / f"shot{shot['id']:02d}_seed{seed}.png")
            print(f"shot {shot['id']} seed {seed}: {time.time() - t:.1f}s -> {path.name}", flush=True)
            opts.append((seed, path))
            manifest[f"{shot['id']}:{seed}"] = {"shot": shot["id"], "seed": seed, "steps": wf[SAMPLER_NODE]["inputs"]["steps"], "workflow": shotlist.get("keyframe_workflow", "keyframe_flux.json"),
                                               "prompt": prompt, "file": path.name,
                                               "created": time.strftime("%Y-%m-%d %H:%M:%S")}
        rows.append((shot["id"], opts))
        manifest_path.write_text(json.dumps(manifest, indent=2))

    if rows:
        contact_sheet(rows, out / "contact_sheet.jpg")
        print(f"contact sheet: {out / 'contact_sheet.jpg'}")


if __name__ == "__main__":
    main()
