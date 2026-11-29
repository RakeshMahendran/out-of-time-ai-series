# Pipeline

Python scripts that turn a shot list into a finished scene by driving ComfyUI through its HTTP API.
Built and tested on 2026-11-28/29 with Episode 1's opening (Scenes 1–2, 7 shots, ~36 s).

## Stages

| # | Script | Does | Model (licence) | Time per unit (shared H200 slice) |
|---|---|---|---|---|
| 0 | `comfy.py` | Tiny ComfyUI client: upload, `POST /prompt`, poll `/history`, download `/view`. `COMFY_URL` picks the instance | — | — |
| 1 | `make_keyframes.py` | Shot list → N seeds per shot → contact sheet + manifest (prompt, seed) | Z-Image Turbo (Apache 2.0) | ~4–8 s per image |
| ✋ | `outputs/<shots>/keyframes/picks.json` | **Human checkpoint**: choose one seed per shot | — | — |
| 2 | `make_clips.py` | Picked keyframe + motion prompt → 5 s clip (81 frames, 16 fps) | Wan 2.2 A14B I2V FP8 + LightX2V 4-step (Apache 2.0) | ~3–5 min per 720p clip |
| 3 | `interpolate.py` | 16 → 32 fps | RIFE 4.9 (MIT) | ~35 s per clip |
| 4 | `make_voice.py` (+ `qa_voice.py`) | VO blocks → WAV per speaker; Whisper checks the words | Indic Parler-TTS (Apache 2.0); faster-whisper | ~real time |
| 5 | `make_music.py` | Score from genre/instrument tags | ACE-Step 1.5 turbo (MIT) | ~2–6 s per 40 s track |
| 6 | `assemble.py` | Crossfades/cuts, title cards, subtitles timed to the VO, "AI dramatisation" label, music ducked under the voice, loudnorm | PyAV, Pillow, ffmpeg | ~2 min |

Character consistency (Module 4):

| Script / file | Does |
|---|---|
| `make_character_dataset.py` | One reference face → ~24 varied shots of the same person (Qwen-Image-Edit-2511, Apache 2.0) + captions with the trigger word |
| `lora/kavin_zimage.yaml` | ai-toolkit config. Kavin = `kvn_man`. Step 1,000 (batch 2, bf16) was the best checkpoint |

Workflow templates (API format) live in `workflows/`; node ids are referenced at the top of each script.

## Run Episode 1's opening

```bash
cd pipeline
PY=~/ComfyUI/.venv/bin/python
$PY make_keyframes.py shots/ep01_opening_v2.json --seeds 4        # then write picks.json
$PY make_clips.py shots/ep01_opening_v2.json
$PY interpolate.py shots/ep01_opening_v2.json
CUDA_VISIBLE_DEVICES=<free slice> .venv-parler/bin/python make_voice.py shots/ep01_opening_v2.json --voices Thoma
.venv/bin/python qa_voice.py shots/ep01_opening_v2.json
$PY make_music.py --name ep01_opening --seconds 40 --seeds 1 2 3
.venv/bin/python assemble.py shots/ep01_opening_v2.json --clips clips32 --fps 32 \
    --voice Thoma --music outputs/music/ep01_opening_seed1.flac --out ep01_opening_v2_Thoma.mp4
```

Generated media goes to `outputs/` and datasets to `datasets/`; both are git-ignored, as are model weights.

## Environments

- `~/ComfyUI/.venv`: ComfyUI + the scripts that only call its API.
- `pipeline/.venv`: Kokoro, faster-whisper, PyAV, imageio-ffmpeg (assembly and QA).
- `pipeline/.venv-parler`: Parler-TTS (pins its own transformers).
- `~/ai-toolkit/.venv`: LoRA training.

## Lessons so far

- FLUX.1 dev outputs are non-commercial → switched keyframes to Z-Image Turbo (also faster and follows prompts better).
- Name props precisely: "surveyor's dumpy level" gave a carpenter's spirit level; describing "brass telescope on a round base with three levelling screws" worked.
- A character LoRA "bleeds" onto other people in the shot. Describe the extras explicitly (e.g. "bare-chested labourers in loincloths") and use strength ~0.9.
- TTS: spell initials phonetically in `tts_text` ("Arr, Vee") and keep the real text for subtitles.
- On a shared GPU, a process that never calls `torch.cuda.empty_cache()` can grow until others stall. Watch `nvidia-smi`.
