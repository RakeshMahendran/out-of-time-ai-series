# CLAUDE.md — Out of Time

Context for Claude Code sessions working in this repo (local machine or the GPU VM).

## Project

"Out of Time" is a monetizable, English-first YouTube series: Kavin, a Coimbatore engineer, time-travels to a different era of Indian history each episode and learns how a real engineering problem was solved. 8–9 minute episodes plus 3–5 Shorts cut from each, released weekly in 10-episode seasons. Tamil comes later, as a separate channel or dub.

- `series/series-bible.md`: characters, visual style, pipeline, episode beats, Season 1, Episode 1 script. This is the source of truth for creative decisions.
- `research/market-research-report.md`: the policy and market research (2026-11-28). Read the playbook and the do/don't table before changing format, topics or packaging.
- `pipeline/`: VM setup and generation code (to be built).

## Environment

- GPU: 40GB, on a **Linux VM**. Everything runs headless over SSH; there's no desktop UI.
- Stack: ComfyUI (driven through its HTTP API: `POST /prompt`, a websocket for progress, `/history` and `/view` for outputs), FLUX.1 dev + character LoRA for keyframes, Wan 2.2 A14B I2V (FP8, 720p) for hero shots, Wan 2.2 TI2V-5B for drafts, Parler-TTS to design voices once, Chatterbox for per-line voice, Whisper for voice QA, FFmpeg for assembly (loudnorm to about -14 LUFS).
- Run models one stage at a time and unload them between stages; don't keep them resident together.
- The script-to-shot-list step uses the Claude API with structured outputs (Python SDK, `claude-opus-5-5`). Credentials come from `ant auth login` or the `ANTHROPIC_API_KEY` environment variable, never from files in the repo.

## Hard rules

- **Automate production, not authorship.** The pipeline is fully automated, but there are three human checkpoints per episode: outline approval, fact-check against named sources, and a final watch-through. Never build a path that publishes without them.
- **Keep the record.** Save dated script drafts, sources, prompts, seeds and rejected takes for every episode. They're the evidence for a YPP appeal.
- **Licenses:** model weights must allow commercial use of their outputs. Don't use XTTS-v2 or F5-TTS (non-commercial). Check the license file of every checkpoint before adding it.
- **Voices are synthetic designed voices.** Never clone a real person's voice. The user won't record their own.
- **Content safety (India):** no AI depictions of deities, idols, temple sanctums, saints or gurus. Keep revered kings stylised or off-screen. Launch with low-risk topics (Pamban, Mettur, Muziris, Iron Pillar). See the report's risk tiers.
- **Every episode must differ:** each one gets a different problem, plot and outcome type (win, fail, someone else solves it, wrong problem). Templated output is what YouTube demonetizes.
- **Disclosure:** tick YouTube's altered/synthetic content box and burn in an on-screen "AI dramatisation" label.
- **Repo hygiene:** this repo is public. Never commit secrets, model weights or generated media (`.gitignore` covers these).

## Working style

- The user is a GenAI engineer learning the diffusion and video side. When building a component, explain the concept briefly and map it to familiar LLM ideas (LoRA, quantization, embeddings). Prefer small steps the user can run and inspect over a large black-box script.
- Python for all pipeline code.
- Historical claims in scripts must be checked against sources before they're recorded. Flag anything unverified.
