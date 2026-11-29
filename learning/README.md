# Learning path

Five modules. Each one teaches a concept and produces part of the 60-second test video (Episode 1, Scenes 1–2). Do them in order on the GPU VM.

| Module | You learn | You produce | Guide |
| --- | --- | --- | --- |
| 1. ComfyUI + FLUX basics | Diffusion, nodes and workflows; steps, guidance and seed; latents and the VAE | First images of Kavin, and a tuned keyframe workflow | [01-comfyui-basics.md](01-comfyui-basics.md) |
| 2. Image-to-video with Wan 2.2 | Video diffusion, frames and fps, motion prompts, mixture-of-experts, FP8, speed-up LoRAs | Shots 1–7 animated as 5-second clips | done in practice: see `pipeline/README.md` (guide to be written) |
| 3. Automation through the API | Workflow API JSON, `POST /prompt`, the websocket, `/history` and `/view`; a shot-list JSON from the Claude API | A Python client that renders a whole shot list unattended | written when we reach it |
| 4. Character consistency | LoRA training on images, datasets, captioning, rank | A Kavin LoRA, plus a before/after comparison across shots | written when we reach it |
| 5. Voice and assembly | Designing voices with Parler-TTS, cloning with Chatterbox, Whisper QA, FFmpeg | The finished 60-second test video | written when we reach it |

## How each module works

1. **Concept.** A short explanation, mapped to LLM ideas you already know.
2. **Do.** Exact steps to run on the VM.
3. **Experiment.** Change one thing at a time and write down what you see. These notes go in `learning/notes/` (your own lab notebook; commit it).
4. **Check yourself.** A few questions. If you can answer them, move on.

## Concept map: diffusion ↔ LLM

| Diffusion / video | Closest LLM idea |
| --- | --- |
| Denoising steps | Generating tokens, except the whole output is refined at once |
| Text encoder (T5, CLIP) | Embedding model |
| VAE (latent ↔ pixels) | Tokenizer encode/decode |
| Guidance / CFG | Roughly how strictly the output follows the prompt |
| Seed | Random seed |
| LoRA | The same LoRA used for LLM fine-tuning |
| FP8 / GGUF weights | Quantization |
| ComfyUI | A local inference server plus a LangGraph-style graph |
| Wan 2.2 A14B high-noise and low-noise experts | Mixture of experts, switched by denoising stage instead of per token |
