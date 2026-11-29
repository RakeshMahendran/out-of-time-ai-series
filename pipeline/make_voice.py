"""Module 5: voiceover with Indic Parler-TTS (Apache 2.0, synthetic Indian-English voices; no cloning).

Run with the separate Parler venv on a free GPU slice:
    CUDA_VISIBLE_DEVICES=<slice> .venv-parler/bin/python make_voice.py shots/ep01_opening_v2.json --voices Raghav Ravi
Writes outputs/<name>/vo/<voice>/vo<N>.wav, best of --takes by Whisper match (checked later by qa_voice.py).
Long passages are split into sentences, voiced one by one and joined with short pauses,
because Parler drifts on long inputs.
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

MODEL = "ai4bharat/indic-parler-tts"
DESC = ("{spk} speaks in a calm, warm, slightly low-pitched voice at a moderate pace, like a storyteller. "
        "The recording is very clear, close-sounding, with no background noise.")
PAUSE_S = 0.35


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("shotlist")
    ap.add_argument("--voices", nargs="+", default=["Raghav"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--blocks", type=int, nargs="*", help="only these VO blocks (1-based)")
    args = ap.parse_args()

    shotlist = json.loads(Path(args.shotlist).read_text())
    root = Path(__file__).parent / "outputs" / Path(args.shotlist).stem / "vo"
    model = ParlerTTSForConditionalGeneration.from_pretrained(MODEL).to("cuda")
    tok = AutoTokenizer.from_pretrained(MODEL)
    dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
    sr = model.config.sampling_rate

    for spk in args.voices:
        out = root / spk
        out.mkdir(parents=True, exist_ok=True)
        desc = dtok(DESC.format(spk=spk), return_tensors="pt").to("cuda")
        for n, block in enumerate(shotlist["vo"], start=1):
            if args.blocks and n not in args.blocks:
                continue
            parts = []
            for sent in sentences(block.get("tts_text", block["text"])):  # tts_text = phonetic spelling for the voice only
                torch.manual_seed(args.seed)
                p = tok(sent, return_tensors="pt").to("cuda")
                audio = model.generate(input_ids=desc.input_ids, attention_mask=desc.attention_mask,
                                       prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
                parts += [audio.cpu().numpy().squeeze(), np.zeros(int(sr * PAUSE_S), dtype=np.float32)]
            wav = np.concatenate(parts[:-1])
            sf.write(out / f"vo{n}.wav", wav, sr)
            print(f"{spk} vo{n}: {len(wav) / sr:.1f}s", flush=True)
        (out / "voice.json").write_text(json.dumps({"model": MODEL, "speaker": spk, "description": DESC.format(spk=spk),
                                                    "seed": args.seed}, indent=2))


if __name__ == "__main__":
    main()
