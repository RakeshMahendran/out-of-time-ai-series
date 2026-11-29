# CLAUDE.md — Out of Time

Context for Claude Code sessions working in this repo (local machine or the GPU VM).

## Project

"Out of Time" is a monetizable, English-first YouTube series: Kavin, a Coimbatore engineer, time-travels to a different era of Indian history each episode and learns how a real engineering problem was solved. 8–9 minute episodes plus 3–5 Shorts cut from each, released weekly in 10-episode seasons. Tamil comes later, as a separate channel or dub.

- `series/series-bible.md`: characters, visual style, pipeline, episode beats, Season 1, Episode 1 script. This is the source of truth for creative decisions.
- `research/market-research-report.md`: the policy and market research (2026-11-28). Read the playbook and the do/don't table before changing format, topics or packaging.
- `pipeline/`: generation code (keyframes, clips, voice, music, assembly) and its README.

## Environment

- GPU: a **shared** NVIDIA H200 server, split with MIG: one 4g.71gb slice (shared with another team's production app, which needs ~10–20 GB) and three 1g.18gb slices (~16 GB usable, 1/7 compute each). Headless over SSH; ComfyUI is reached through an SSH tunnel. Pin each job to a slice with `CUDA_VISIBLE_DEVICES=<MIG UUID>` and check `nvidia-smi` before starting heavy work. The driver is CUDA 12.8, so some CUDA-13 kernels fail (e.g. ACE-Step's audio-code LLM: keep `generate_audio_codes` off).
- Stack (all commercial-use licences, verified 2026-11-29): ComfyUI driven through its HTTP API (`pipeline/comfy.py`); **Z-Image Turbo** + character LoRA for keyframes; **Qwen-Image-Edit-2511** to build LoRA datasets from one reference face; **ai-toolkit** for LoRA training; **Wan 2.2 A14B I2V** (FP8, 720p) + **LightX2V 4-step LoRA** for clips; **RIFE** 16→32 fps; **Indic Parler-TTS** for synthetic Indian-English voices (Kokoro fallback); **faster-whisper** for voice QA; **ACE-Step 1.5** for music; ffmpeg (imageio-ffmpeg) for loudnorm to about -14 LUFS. How to run each stage: `pipeline/README.md`.
- **Not for production:** FLUX.1 dev (non-commercial licence covers its outputs too). Keep it for learning only.
- Run models one stage at a time per slice; parallelise by putting different stages on different slices.
- The script-to-shot-list step uses the Claude API with structured outputs (Python SDK, `claude-opus-5-5`). Credentials come from `ant auth login` or the `ANTHROPIC_API_KEY` environment variable, never from files in the repo.

## Hard rules

- **Automate production, not authorship.** The pipeline is fully automated, but there are three human checkpoints per episode: outline approval, fact-check against named sources, and a final watch-through. Never build a path that publishes without them.
- **Keep the record.** Save dated script drafts, sources, prompts, seeds and rejected takes for every episode. They're the evidence for a YPP appeal.
- **Licenses:** model weights must allow commercial use of their outputs. Don't use XTTS-v2 or F5-TTS (non-commercial). Check the license file of every checkpoint before adding it.
- **Voices are synthetic designed voices.** Never clone a real person's voice. The user won't record their own.
- **Music:** never use film music or covers of it. Generate our own (ACE-Step) or use the YouTube Audio Library. Prompts describe genre, instruments and mood; never name a composer, artist or film. Save prompt + seed for every track, and upload each episode as Private first to check Content ID.
- **Tokens:** never write Hugging Face or GitHub tokens to disk or into the repo; pass them as a one-off environment variable.
- **Content safety (India):** no AI depictions of deities, idols, temple sanctums, saints or gurus. Keep revered kings stylised or off-screen. Launch with low-risk topics (Pamban, Mettur, Muziris, Iron Pillar). See the report's risk tiers.
- **Every episode must differ:** each one gets a different problem, plot and outcome type (win, fail, someone else solves it, wrong problem). Templated output is what YouTube demonetizes.
- **Disclosure:** tick YouTube's altered/synthetic content box and burn in an on-screen "AI dramatisation" label.
- **Repo hygiene:** this repo is public. Never commit secrets, model weights or generated media (`.gitignore` covers these).

## Working style

- The user is a GenAI engineer learning the diffusion and video side. When building a component, explain the concept briefly and map it to familiar LLM ideas (LoRA, quantization, embeddings). Prefer small steps the user can run and inspect over a large black-box script.
- Python for all pipeline code.
- Historical claims in scripts must be checked against sources before they're recorded. Flag anything unverified.
