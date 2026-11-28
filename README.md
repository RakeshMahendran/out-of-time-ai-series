# Out of Time — AI-generated history series

An English-first YouTube series in which a Coimbatore engineer time-travels through Indian history and learns how real engineering problems were solved. Production runs on open models (FLUX, Wan 2.2, Chatterbox) on a 40GB Linux GPU VM; humans own the story and the fact-check.

## What's in this repo

| Path | Contents |
| --- | --- |
| `series/series-bible.md` | Premise, characters, visual style, pipeline, episode structure, Season 1 slate, full Episode 1 script |
| `research/market-research-report.md` | Market research (2026-11-28): why AI channels got demonetized, what successful channels do, the Indian history niche and its risks, YPP rules incl. the Feb 2027 changes, and the playbook + do/don't list |
| `CLAUDE.md` | Project context and rules for Claude Code sessions (here and on the VM) |
| `research/notes/` | Raw research notes behind the report, with sources |
| `learning/` | Hands-on learning path (Module 1: ComfyUI + FLUX basics) |
| `pipeline/` | *(coming next)* VM setup and the ComfyUI-API generation scripts |

## Key decisions so far

- **Format:** 8–9 minute long-form episodes, 3–5 Shorts cut from each, weekly, 10-episode seasons.
- **Automate production, not authorship:** three human checkpoints per episode — outline, fact-check, final watch-through.
- **Launch with low-risk topics** (Pamban, Mettur, Muziris, Iron Pillar); no AI depictions of deities, sanctums or revered kings.
- **Audience:** global English (US/UK) first; Tamil later as a separate channel or dub.
- **Monetization target:** plan for the Feb 2027 bar — 1,000 subscribers + 8,000 watch hours in 12 months.

## Using it on the GPU VM

```bash
git clone https://github.com/RakeshMahendran/out-of-time-ai-series.git
cd out-of-time-ai-series
```

Model weights, generated media and secrets are git-ignored — keep API keys in environment variables, never in the repo.
