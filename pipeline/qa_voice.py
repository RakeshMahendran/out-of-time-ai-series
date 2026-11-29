"""Voice QA: transcribe each VO take with Whisper and compare to the script (word match ratio).

    python qa_voice.py shots/ep01_opening_v2.json
"""
import argparse, difflib, json, re
from pathlib import Path
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel

NUM = {"2,000": "two thousand", "2000": "two thousand"}

def norm(s):
    s = s.lower()
    for k, v in NUM.items(): s = s.replace(k, v)
    return re.sub(r"[^a-z ]", " ", s).split()

def load16k(f):
    a, sr = sf.read(f, dtype="float32"); a = a.mean(1) if a.ndim > 1 else a
    n = int(len(a) * 16000 / sr); return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("shotlist"); a = ap.parse_args()
    s = json.loads(Path(a.shotlist).read_text())
    root = Path(__file__).parent / "outputs" / Path(a.shotlist).stem / "vo"
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    report = {}
    for vdir in sorted(p for p in root.iterdir() if p.is_dir()):
        for n, block in enumerate(s["vo"], start=1):
            f = vdir / f"vo{n}.wav"
            segs, _ = m.transcribe(load16k(f), language="en"); hyp = " ".join(x.text for x in segs).strip()
            r = difflib.SequenceMatcher(None, norm(block["text"]), norm(hyp)).ratio()
            dur = sf.info(f).duration
            report[f"{vdir.name}/vo{n}"] = {"match": round(r, 3), "seconds": round(dur, 1), "heard": hyp}
            print(f"{vdir.name:8s} vo{n}  match {r:.2f}  {dur:5.1f}s  | {hyp[:110]}")
    (root / "qa.json").write_text(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
