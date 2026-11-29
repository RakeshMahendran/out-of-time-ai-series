"""Module 4, step 1: one reference face -> a varied LoRA training set (Qwen-Image-Edit-2511).

Why: a LoRA learns "who" from many images of the same person in different poses,
lighting and places. We only have one face we like, so an image-editing model
re-renders that same person in new situations.

    python make_character_dataset.py outputs/kavin_ref/KAVIN_REFERENCE.png --name kavin
Writes datasets/<name>/NN.png + NN.txt (caption with the trigger word) for review.
"""
import argparse
import copy
import json
import time
from pathlib import Path

import comfy

KEEP = ("Keep exactly the same man: same face, same thin rimless round glasses, same short curly black hair, "
        "same light stubble and skin tone. Photorealistic, 35mm photo. ")
# (edit instruction, caption after the trigger word, width, height)
VARIATIONS = [
    ("Turn his head to a three-quarter view facing left, neutral grey background.", "three-quarter view facing left, grey shirt, plain background", 1024, 1024),
    ("Turn his head to a three-quarter view facing right, neutral grey background.", "three-quarter view facing right, grey shirt, plain background", 1024, 1024),
    ("Show him in left profile, side view of the face.", "side profile facing left, plain background", 1024, 1024),
    ("Make him laugh openly, eyes creased.", "laughing, close-up portrait", 1024, 1024),
    ("Give him a worried, serious expression with a slight frown.", "worried serious expression, close-up portrait", 1024, 1024),
    ("Make him shout in surprise, mouth open, eyebrows raised.", "shouting in surprise, close-up", 1024, 1024),
    ("Show him looking down, reading a small notebook, soft window light.", "looking down reading a notebook, indoors", 1024, 1024),
    ("Full-body photo: standing on a Coimbatore street, grey half-sleeve shirt, khaki cargo trousers, black digital watch, canvas sling bag.", "full body standing on a city street, khaki cargo trousers, canvas sling bag", 832, 1216),
    ("Full-body photo: walking along a sandy riverbank at sunrise, khaki cargo trousers, canvas sling bag, palm trees behind.", "full body walking on a sandy riverbank at sunrise", 832, 1216),
    ("Medium shot: he stands waist-deep in a brown river, shirt wet, water splashing, daylight.", "waist-deep in a brown river, wet shirt, medium shot", 1216, 832),
    ("Medium shot at night: he sits at a wooden table lit only by an oil lamp, warm light on his face, dark room.", "sitting at a wooden table at night lit by an oil lamp", 1216, 832),
    ("Low-angle close-up, looking up at something in awe, bright sky behind.", "low angle close-up looking up in awe, sky behind", 1024, 1024),
    ("He shades his eyes with one hand and squints in harsh midday sun, outdoors.", "squinting in harsh sunlight, hand shading eyes, outdoors", 1024, 1024),
    ("Cool blue evening light from a window, calm expression, indoors.", "cool blue evening light, indoors, calm", 1024, 1024),
    ("He crouches on wet river sand scooping sand in his hand, medium shot, daylight.", "crouching on river sand scooping sand, medium shot", 1216, 832),
    ("Medium shot in an ancient riverside work camp with thatched shelters and cooking smoke behind him, morning light.", "standing in an ancient riverside work camp, thatched shelters behind", 1216, 832),
    ("Tired and sweaty, dust on his face and glasses, hot day.", "tired and sweaty, dusty face, close-up", 1024, 1024),
    ("Smiling gently, warm golden-hour sunlight from the side.", "gentle smile, golden hour side light", 1024, 1024),
    ("Three-quarter full-body view, walking toward the camera on a dirt path, canvas sling bag over his shoulder.", "three-quarter view walking toward camera on a dirt path, sling bag", 832, 1216),
    ("Side view walking to the right, full body, khaki cargo trousers, plain outdoor background.", "side view walking, full body", 1216, 832),
    ("Close-up at night, firelight reflecting in his glasses, thoughtful.", "close-up at night, firelight on his face, thoughtful", 1024, 1024),
    ("Over-the-shoulder angle from behind and to the side, he looks at a river in the distance.", "seen from behind over the shoulder, looking at a river", 1216, 832),
    ("He kneels and draws lines in wet sand with a stick, concentrated, daylight.", "kneeling and drawing in wet sand with a stick", 1216, 832),
    ("Confused expression, looking around, outdoors on a riverbank in morning haze.", "confused, looking around, riverbank in morning haze", 1024, 1024),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("reference")
    ap.add_argument("--name", default="kavin")
    ap.add_argument("--trigger", default="kvn_man")
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--only", type=int, nargs="*")
    args = ap.parse_args()

    out = Path(__file__).parent / "datasets" / args.name
    out.mkdir(parents=True, exist_ok=True)
    ref = Path(args.reference)
    base = comfy.load_workflow("character_edit_qwen.json")
    base["4"]["inputs"]["image"] = comfy.upload_image(ref)
    record = {"reference": str(ref), "model": "Qwen-Image-Edit-2511 fp8 (Apache 2.0)", "items": []}

    # The reference itself is item 00.
    (out / "00.png").write_bytes(ref.read_bytes())
    (out / "00.txt").write_text(f"{args.trigger}, close-up portrait looking at the camera, grey shirt, plain background")

    for i, (edit, caption, w, h) in enumerate(VARIATIONS, start=1):
        if args.only and i not in args.only:
            continue
        wf = copy.deepcopy(base)
        wf["6"]["inputs"]["prompt"] = KEEP + edit
        wf["10"]["inputs"].update(width=w, height=h)
        wf["11"]["inputs"].update(seed=i, steps=args.steps)
        wf["13"]["inputs"]["filename_prefix"] = f"dataset/{args.name}_{i:02d}"
        t = time.time()
        comfy.download(comfy.run(wf, poll=3)[0], out / f"{i:02d}.png")
        (out / f"{i:02d}.txt").write_text(f"{args.trigger}, {caption}")
        print(f"{i:02d} {time.time() - t:.0f}s  {caption}", flush=True)
        record["items"].append({"n": i, "edit": edit, "caption": caption, "seed": i, "size": [w, h]})
        (out / "dataset_record.json").write_text(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
