"""Module 5: background score with ACE-Step 1.5 (MIT) via ComfyUI.

    python make_music.py --seconds 40 --seeds 1 2 3 --tags "..."
Writes outputs/music/<name>_seed<N>.flac
"""
import argparse, copy, json, time
from pathlib import Path
import comfy

DEFAULT_TAGS = ("cinematic film score, instrumental, no vocals, slow and wondrous, bansuri flute melody, "
                "veena plucks, soft tanpura drone, gentle frame drum, warm strings swell, South Indian classical influence, "
                "documentary soundtrack, mysterious opening that builds")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="score")
    ap.add_argument("--seconds", type=float, default=40)
    ap.add_argument("--bpm", type=int, default=72)
    ap.add_argument("--key", default="D minor")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1])
    ap.add_argument("--tags", default=DEFAULT_TAGS)
    a = ap.parse_args()
    out = Path(__file__).parent / "outputs" / "music"
    base = comfy.load_workflow("music_ace_step.json")
    for s in a.seeds:
        wf = copy.deepcopy(base)
        wf["2"]["inputs"].update(tags=a.tags, seed=s, bpm=a.bpm, duration=a.seconds, keyscale=a.key)
        wf["5"]["inputs"]["seconds"] = a.seconds
        wf["6"]["inputs"]["seed"] = s
        wf["8"]["inputs"]["filename_prefix"] = f"music/{a.name}_seed{s}"
        t = time.time()
        res = comfy.run_any(wf)
        for item in res.get("audio", []):
            dest = comfy.download(item, out / f"{a.name}_seed{s}{Path(item['filename']).suffix}")
            print(f"seed {s}: {time.time()-t:.0f}s -> {dest.name}", flush=True)
        (out / f"{a.name}_seed{s}.json").write_text(json.dumps({"tags": a.tags, "seed": s, "bpm": a.bpm, "key": a.key,
                                                               "seconds": a.seconds, "model": "ACE-Step 1.5 turbo (MIT)"}, indent=2))

if __name__ == "__main__":
    main()
