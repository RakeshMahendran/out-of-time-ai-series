# Module 1: ComfyUI and FLUX basics

**Goal:** understand how a diffusion image is made, run ComfyUI on the VM, and produce a keyframe of Kavin you're happy with.
**Time:** 3–4 hours.
**Output:** `pipeline/workflows/keyframe_flux.json` and your notes in `learning/notes/01.md`.

---

## 1. Concept: what happens when you generate an image

```
prompt ──► Text encoder (CLIP-L + T5) ──► embeddings ─┐
                                                      ▼
random noise (from seed) ──► [ FLUX transformer × N steps ] ──► clean latent ──► VAE decode ──► image
                                   ▲
                            guidance strength
```

- **Latent:** FLUX doesn't work on pixels. It works on a compressed "latent" image, roughly 8× smaller on each side. The **VAE** turns the latent back into pixels at the end, much like a tokenizer decoding token IDs into text.
- **Steps:** each step predicts a little less noise. More steps give finer detail, up to a point where extra steps add nothing.
- **Seed:** this fixes the starting noise. With the same seed, prompt and settings you get the same image. That makes results reproducible and lets you test one change at a time.
- **Guidance:** how strongly the image is pushed toward the prompt. FLUX dev is *guidance-distilled*: guidance is passed in through a **FluxGuidance** node (about 3.5), and the sampler's CFG stays at **1.0**. Raising CFG on FLUX dev produces burnt, over-saturated images. That's one of the classic beginner mistakes.
- **Sampler and scheduler:** the algorithm for taking the steps. For FLUX, start with `euler` + `simple`.

**ComfyUI** makes each of these a **node** (a box) and connects them into a **workflow** (a graph). The graph *is* the program.

---

## 2. Do: install ComfyUI on the VM

```bash
# 0. Check the GPU and disk space (models take about 30–100 GB)
nvidia-smi
df -h ~

# 1. Get ComfyUI and create a Python environment
git clone https://github.com/comfyanonymous/ComfyUI.git ~/ComfyUI
cd ~/ComfyUI
python3 -m venv .venv
source .venv/bin/activate

# 2. Install PyTorch with CUDA. Pick the command that matches your CUDA
#    version from https://pytorch.org/get-started/locally/ , for example:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124

# 3. Install ComfyUI's requirements
pip install -r requirements.txt

# 4. Start it. Bind to localhost only and never expose this port publicly.
python main.py --listen 127.0.0.1 --port 8188
```

**Open it from your laptop** with an SSH tunnel (run this on your laptop, not on the VM):

```bash
ssh -L 8188:localhost:8188 <user>@<vm-address>
```

Then open **http://localhost:8188** in your laptop's browser. The UI is running on the VM's GPU, and you're viewing it through the tunnel.

> Tip: run ComfyUI inside `tmux` so it keeps running if your SSH session drops: `tmux new -s comfy`, then start it; detach with `Ctrl-b d`; reattach with `tmux attach -t comfy`.

### Get the FLUX model

The easiest route is a built-in template. In the ComfyUI menu, go to **Workflow → Browse Templates → Flux → Flux Dev**. The template loads the graph and lists the model files it needs, with download links.

- FLUX.1 dev is a **gated** model on Hugging Face. Log in there, accept its license, then download. For downloads on the VM, use `huggingface-cli login` and a token you create on Hugging Face. Keep the token out of the repo.
- Files go into `~/ComfyUI/models/` subfolders: `checkpoints/`, `diffusion_models/`, `text_encoders/`, `vae/`, `loras/`. The template tells you which file goes where.
- With 40GB of VRAM, the **FP8** version is the comfortable choice, and its quality is almost the same as full precision.
- **License check:** FLUX.1 dev's licence (v1.1.1) is **non-commercial for the weights *and* the images they produce**, so we only use it for learning in this module. Production keyframes use **Z-Image Turbo (Apache 2.0)**, which runs with the same kind of graph: `pipeline/workflows/keyframe_zimage.json`.

Click **Run** (Queue). Your first image should appear in a few seconds to a minute.

---

## 3. Read the graph: what each node does

Click each node and match it to the diagram in section 1:

| Node | Role | LLM analogy |
| --- | --- | --- |
| Load Checkpoint / Load Diffusion Model | Loads the FLUX transformer weights onto the GPU | Loading model weights |
| DualCLIPLoader / text encoders | Loads CLIP-L and T5 | Loading the embedding model |
| CLIP Text Encode | Turns your prompt into embeddings | Embedding the prompt |
| FluxGuidance | Sets the guidance strength (about 3.5) | Similar in effect to temperature, but it controls how closely the prompt is followed |
| Empty Latent Image | Sets the canvas size (e.g. 1280×720) | `max_tokens`, sort of: the shape of the output |
| KSampler | Runs the N denoising steps with the given seed, sampler and scheduler | The generation loop |
| VAE Decode | Turns the latent into pixels | Detokenizing |
| Save Image | Writes the PNG to `~/ComfyUI/output/` | Returning the response |

---

## 4. Experiment: change one thing at a time

Use this prompt, and keep the **seed fixed** (set "control after generate" to `fixed`):

```
cinematic portrait of a 29-year-old South Indian man, lean build, short curly black hair, thin rimless glasses, light stubble, grey half-sleeve cotton shirt with a pen in the chest pocket, khaki cargo trousers, black digital watch, canvas sling bag, warm natural light, 35mm film look, shallow depth of field
```

Write what you see in `learning/notes/01.md`, along with the generation time each time.

| # | Change | What to look for |
| --- | --- | --- |
| E1 | Steps: 4 → 10 → 20 → 30 → 50 | Where does detail stop improving? This is your quality/speed tradeoff. |
| E2 | FluxGuidance: 1.5 → 3.5 → 6 → 10 | Low gives loose and dreamy images; high gives harsh contrast and plastic skin. Find the best value. |
| E3 | KSampler CFG: 1.0 → 3.0 (with guidance at 3.5) | See for yourself why CFG stays at 1.0 on FLUX dev. |
| E4 | Seed: try 5 different seeds | Same prompt, different people. **This is why we'll need a LoRA in Module 4.** |
| E5 | Resolution: 1024×1024 → 1280×720 → 1920×1080 | How time and VRAM grow. Watch `nvidia-smi` in a second SSH window. |
| E6 | Prompt order: move "thin rimless glasses" to the end | Do earlier words carry more weight? |
| E7 | Add the series style suffix (from `series/series-bible.md`) | Does every shot now look like it belongs to the same show? |

When you're done, choose your **default settings** (steps, guidance, resolution) and write them down. They become the keyframe defaults in the pipeline.

---

## 5. Save the workflow for automation

1. **Save the graph:** Workflow → Save. This keeps the UI layout.
2. **Save the API version:** Workflow → **Export (API)**. Save it as `pipeline/workflows/keyframe_flux.json` and commit it. If you don't see this option, turn on the developer/API option in Settings.

Open the exported JSON. It's a dictionary of `node_id → {class_type, inputs}`, with no layout data. In Module 3, Python will load this file, replace the prompt text, seed and file name for each shot, and send it to ComfyUI. Find the node IDs for the **prompt** and the **seed** now, and note them down.

A quick taste of Module 3: queue the exported workflow from the VM's terminal.

```bash
python3 - <<'EOF'
import json, urllib.request
wf = json.load(open("pipeline/workflows/keyframe_flux.json"))
body = json.dumps({"prompt": wf}).encode()
req = urllib.request.Request("http://127.0.0.1:8188/prompt", data=body,
                             headers={"Content-Type": "application/json"})
print(urllib.request.urlopen(req).read().decode())   # returns a prompt_id
EOF
```

A new image will appear in `~/ComfyUI/output/`, generated without touching the UI. That's the core of the whole automation.

---

## 6. Check yourself

1. Why does FLUX work in latent space, and which node converts the result back to pixels?
2. You get a great image and want three small variations of it. What do you keep fixed, and what do you change?
3. Why do we keep CFG at 1.0 on FLUX dev and control strength with FluxGuidance instead?
4. Experiment E4 gave five different faces. Why is that a problem for a series, and what fixes it?
5. What's the difference between the normal saved workflow and the API export?

If you can answer all five, you're ready for **Module 2: image-to-video with Wan 2.2**.
