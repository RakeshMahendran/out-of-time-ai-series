# Out of Time — Series Bible & Episode 1

> Draft v1, 2026-11-28. Source of truth for characters, style and episode structure.
> **Pending update from the market research** (see `../research/market-research-report.md`): reorder Season 1 by topic risk, make episodes 8–9 min, add the three human checkpoints and on-screen "documented / dramatised" labels.

## Premise

**Logline:** A Coimbatore pump engineer touches his great-grandfather's brass surveying level and wakes up in a different era of Indian history each episode. He can only get home once he understands how the people there solved a real engineering problem.

Working title: *Out of Time*. English first, written so a Tamil dub drops in later. Long-form episodes run 7–9 minutes, with 3 Shorts cut from each.

**The hook of the series:** Kavin arrives sure that modern engineering beats the past. Every episode the past proves him wrong, or proves him right in a way that costs him something. The viewer learns real history through his mistakes.

**Why this passes YouTube's "inauthentic content" rule:**

- **Different situation and outcome every episode.** New era, new place, new problem. Endings rotate between win, fail, someone else solves it, and the wrong problem entirely.
- **Original writing and research.** Each script is built on sourced history, and the final Paati scene separates fact from dramatization.
- **A narrative arc.** Every episode has a cold open, a problem, attempts, a resolution and a cliffhanger, plus a season-long mystery (Ilai).
- **No AI "expert" persona.** Kavin is a fictional character in a drama. He never gives health, legal, financial or political advice.
- **Disclosure.** The scenes are realistic, so tick "Altered or synthetic content: Yes" on every upload.

## Characters

Four recurring characters. Kavin appears in every era; Paati bookends each episode in the present; Ilai is the season mystery; the brass level is the device that moves him through time.

| Character | Look (fixed every episode) | Goal | Flaw | Habit |
| --- | --- | --- | --- | --- |
| **Kavin Raj**, 29, mechanical engineer at a Coimbatore pump factory | Lean, short curly black hair, thin rimless glasses, light stubble, grey half-sleeve cotton shirt with a pen in the pocket, khaki cargo trousers, black digital watch, worn canvas sling bag | Get home, and secretly prove he's as good as the great-grandfather everyone talks about | Assumes modern methods are always better; talks before he observes | Sketches calculations on anything (palm leaf, sand, his arm) and mutters "Okay. Let's do the numbers." |
| **Paati** (Lakshmi Ammal), 78, his grandmother, retired Tamil teacher | Silver hair in a low bun, cotton sari in muted green, reading glasses on a chain, sits on a wooden easy chair on a tiled verandah | Keep the family's story alive | Knows more about the brass level than she admits | Answers his questions with a proverb, then the actual fact |
| **Ilai**, appears 15–16 years old | Sharp eyes, a small scar on the left eyebrow, hair tied with a red thread. Costume changes with the era; face, scar and thread never do | Unknown, the season's mystery | — | Carries a knotted measuring cord; says one line per episode that shows she knows who Kavin is |
| **The brass level** | A 1930s surveyor's dumpy level, brass and black enamel, with a cracked spirit bubble and the initials "R.V." engraved | The device: touch it and the bubble glows; he wakes in another era | Only returns him once the bubble settles level, which happens when he understands the era's problem | — |

**Character reference prompts (Z-Image Turbo).** Generate a close-up portrait per character, pick one as the reference face, turn it into ~25 varied shots of the same person with Qwen-Image-Edit-2511, and train a character LoRA so the face stays consistent across 60+ shots. (Kavin's LoRA: `pipeline/lora/kavin_zimage.yaml`, trigger word `kvn_man`.)

- **Kavin:** `cinematic portrait of a 29-year-old South Indian man, lean build, short curly black hair, thin rimless glasses, light stubble, grey half-sleeve cotton shirt with a pen in the chest pocket, khaki cargo trousers, black digital watch, canvas sling bag, warm natural light, 35mm film look, shallow depth of field`
- **Paati:** `cinematic portrait of a 78-year-old Tamil grandmother, silver hair in a low bun, muted green cotton sari, reading glasses on a chain, seated on a wooden easy chair on a red-tiled verandah, late afternoon light, 35mm film look`
- **Ilai:** `cinematic portrait of a 15-year-old South Indian girl, sharp watchful eyes, small scar through the left eyebrow, hair tied with a red thread, holding a knotted rope measuring cord, neutral expression, 35mm film look` (add the era's costume per episode)
- **Brass level:** `antique 1930s brass surveyor's dumpy level with black enamel, cracked glass spirit bubble, engraved initials R.V., on a wooden table, macro shot, warm lamp light`

## Visual style and production rules

The look is grounded cinematic realism: warm, dusty, lived-in, never glossy fantasy. Every shot prompt ends with the same style suffix so all the episodes match.

**Style suffix:** `cinematic film still, 35mm anamorphic, natural light, warm earthy color grade, subtle film grain, realistic textures, historically accurate South Asian setting`

**Rules that make AI video work for this format:**

1. **Voiceover, not lip-sync.** Kavin narrates in first person. Characters are shown in wide or over-the-shoulder shots, or with their mouths out of frame. This avoids the hardest thing for open models, synced talking faces.
2. **Keyframe first, then animate.** For every shot, make a still with Z-Image Turbo plus the character LoRA, then animate it with Wan 2.2 image-to-video. Never use text-to-video for shots with a character in them.
3. **One action per clip.** Each 5-second clip carries one clear motion ("he wades forward", "the boulder drops"). Complex action is cut across shots, not crammed into one.
4. **Fixed palette per era.** Each episode picks two dominant colors (Ep 1: river-mud brown and Kaveri green). Present-day Paati scenes are always cool blue evening light, so the viewer knows instantly when they're home.
5. **Diagram overlays.** The "how it worked" beat uses simple animated line diagrams (Manim or similar), not AI video. They're accurate, and they add authored content to every episode.

**Pipeline (shared H200 GPU server, MIG slices; see `pipeline/README.md`)**. Every model here allows commercial use of its outputs (checked 2026-11-29):

| Stage | Tool | Notes |
| --- | --- | --- |
| Script | Claude, plus human-approved outline and fact-check | Draft, then verify every fact against sources |
| Shot list | Claude API (structured outputs) → JSON | Shot number, keyframe prompt, motion prompt, VO line, emotion tag |
| Keyframes | Z-Image Turbo (Apache 2.0) + character LoRA in ComfyUI | 8 steps, ~4 s per 1280×720 image. FLUX.1 dev is **not** used: its licence is non-commercial for outputs too |
| Character LoRA | ai-toolkit (MIT) on Z-Image, dataset from Qwen-Image-Edit-2511 (Apache 2.0) | ~25 images, rank 32, 1,000 steps × batch 2 |
| Hero shots | Wan 2.2 A14B I2V, FP8, 720p, about 5 s per clip (Apache 2.0) | LightX2V 4-step LoRA (Apache 2.0): ~3–5 min per clip vs ~29 min at 20 steps |
| Smooth motion | RIFE 4.9 (MIT) | 16 → 32 fps |
| Drafts / B-roll | Wan 2.2 TI2V-5B | Faster; fine for landscapes and crowds |
| Voice | Indic Parler-TTS (Apache 2.0, gated: accept on Hugging Face) — synthetic Indian-English speakers; Kokoro (Apache 2.0) fallback | Never clone a real voice. Avoid XTTS-v2 and F5-TTS weights: non-commercial licenses. Use `tts_text` for phonetic spellings (e.g. initials) |
| Voice QA | Whisper → compare transcript to script, pick best of 3 takes | Catches skipped / garbled words |
| Music / SFX | ACE-Step 1.5 (MIT), generated per episode; YouTube Audio Library as backup | **No film music, ever.** Prompt by genre and instruments, never by artist or film name. Upload as Private first to check Content ID |
| Assembly | FFmpeg (loudnorm to about -14 LUFS), captions | Also export SRT for the Tamil track later |

**Budget per episode:** about 60–70 clips for an 8-minute episode, plus diagram and still shots. Roughly a day of GPU time per episode. One episode a week at first.

## Episode structure

Every episode hits the same nine beats in about 8 minutes. Only the beats repeat: setting, problem and outcome change every time.

| Time | Beat | What happens |
| --- | --- | --- |
| 0:00–0:15 | Cold open | Kavin in the middle of the crisis, at its most visual moment. One line of VO. |
| 0:15–0:45 | Arrival | He wakes up. Title card with place and year. He works out where he is. |
| 0:45–2:00 | The world | A sensory tour: food, work, sounds, how ordinary people live. |
| 2:00–3:00 | The problem | A real engineering problem of that era, with human stakes. |
| 3:00–5:00 | Kavin tries | His modern idea, and why it fails or doesn't fit. |
| 5:00–6:30 | How they did it | The real historical technique, with a diagram overlay. |
| 6:30–7:15 | Outcome | Rotates every episode (see below). The bubble on the brass level settles. |
| 7:15–7:45 | Paati | Back home. She separates what's documented from what's legend. |
| 7:45–8:00 | Cliffhanger | An Ilai clue, then a glimpse of the next era. |

**Outcome rotation**, so no two episodes in a row end the same way: **win** (Kavin's idea helps), **fail** (he makes it worse and has to watch the locals fix it), **someone else** (a local solves it; Kavin only witnesses), **wrong problem** (he was solving the wrong thing all along).

**Shorts cut from each episode (3 per episode, vertical crop, 30–60 s):**

1. The cold open plus the reveal of the year: "I woke up in 150 CE"
2. The "how they did it" diagram beat: "How a 2,000-year-old dam still works"
3. Paati's myth-versus-fact moment

Each Short ends with "Full episode on the channel" so it feeds long-form watch hours, which are what count toward the Partner Program. Shorts views don't count toward watch hours.

**Release plan and target:** Season 1 is 10 full episodes, released one a week, with 30 Shorts released three a week between them. Applications from February 1, 2027 need 1,000 subscribers and 8,000 watch hours in 12 months — roughly 120,000–140,000 episode views a year. Plan on needing Season 2 as well.

## Season 1: ten episodes (draft order — to be reordered by risk)

Dates are approximate and need checking during research for each episode.

| # | Title | Era and place | The problem | Outcome |
| --- | --- | --- | --- | --- |
| 1 | The Dam on Sand | Kallanai (Grand Anicut), Kaveri, Chola era, c. 2nd century CE | How do you build on a riverbed that is pure moving sand? Kavin thinks they need a storage dam. | Wrong problem: it's a diversion weir, never meant to hold water back |
| 2 | The Stone in the Sky | Thanjavur, 1010 CE, the Brihadeeswarar temple | Getting the giant capstone to the top of the tower | Someone else: the sthapati's crew solves it; Paati explains why the ramp story is disputed |
| 3 | Pepper and Wind | Muziris, Kerala coast, 1st century CE | A Roman-bound pepper ship has to sail on the exact monsoon window | Fail: Kavin's "faster" timing gets the ship stuck for a season |
| 4 | The City That Saved Rain | Dholavira, Kutch, c. 2500 BCE | A desert city has to store a year of water from a few days of rain | Win: his flow-rate maths helps size a new reservoir cut |
| 5 | The Pillar That Won't Rust | Iron Pillar, Gupta era, c. 400 CE | Kavin thinks forging a 6-tonne pillar is the challenge | Wrong problem: the real mystery is why it barely rusts |
| 6 | The Queen's Well | Rani ki Vav, Patan, 11th century | A drought, and a queen's plan to build down instead of up | Someone else: the stepwell's builders |
| 7 | Water for a Capital | Hampi, Vijayanagara, c. 1520 | A channel breaks days before the Mahanavami festival | Win: a repair from modern ideas and local stone |
| 8 | Measuring the Sun | Jaipur, 1730s, Jantar Mantar | Predicting an eclipse; Kavin bets his phone against the masonry instruments | Fail: the phone dies, the stone instruments are right |
| 9 | The Bridge That Opens | Pamban, 1914 | A rail bridge across the sea that has to let ships through | Someone else: he watches the lift span open for the first time |
| 10 | R.V. | Mettur Dam survey, 1930s | He meets his great-grandfather on the survey team | Win, plus the season reveal about Ilai |

**Research-based risk tiers** (from the market research): Low — Pamban, Mettur, Muziris, Rani ki Vav, Iron Pillar (as metallurgy). Medium — Kallanai, Hampi, Dholavira. High — Brihadeeswarar, any deity/sanctum, revered kings on screen.

**More seasons:** Konark, Grand Trunk Road, Golconda, Kolar gold mines, Nalanda, Mughal garden hydraulics, Lothal dockyard, Kolkata tram, and more.

## Episode 1 script: "The Dam on Sand"

About 8 minutes, roughly 1,050 words of voiceover at 140 words a minute, and 34 shots. Outcome: wrong problem. Palette: river-mud brown and Kaveri green. VO is Kavin unless marked. Each shot prompt gets the style suffix appended.

**Fact-check notes from research:** Kallanai is the world's fourth-oldest water-diversion structure still in use (not "the oldest dam"). Attribution to Karikala rests on Sangam tradition, not an inscription; the British remodelled it in the 19th century. Verify all figures before recording.

### Scene 1: Cold open (0:00–0:15)

1. `wide aerial shot of a broad sandy river in flood, hundreds of ancient Tamil labourers in loincloths forming lines across the water, carrying large rough boulders, dawn haze`
2. `medium shot, Kavin waist-deep in brown river water among labourers, glasses splashed, shouting, a boulder lowered on ropes beside him`
3. `close-up of a huge boulder dropping into churning water, splash in slow motion`

**VO:** "Two thousand years ago, these people built a dam on sand. And I was about to tell them they were doing it wrong."

**Title card:** *OUT OF TIME*

### Scene 2: The brass level (0:15–0:45)

4. `night, interior of an old Coimbatore house, ceiling fan stops as power cuts, single oil lamp lit, cool blue moonlight through window bars`
5. `close-up of Kavin's hand brushing dust off an antique brass surveyor's level on a wooden table, the spirit bubble begins to glow amber`
6. `extreme close-up of the glowing bubble, light flaring to white, frame dissolves`
7. `Kavin waking face-down on a sandy riverbank at sunrise, sitting up, confused, river and palm trees behind him`

**VO:** "Paati said my great-grandfather surveyed half the rivers in Tamil Nadu with this thing. During a power cut, I picked it up to look at the initials. R.V. The bubble lit up. Then I was lying on a riverbank, and the power lines were gone. So were the roads, and the twenty-first century."

**Title card:** *The Kaveri river, c. 150 CE*

### Scene 3: The world (0:45–2:00)

8. `wide shot of an ancient riverside work camp, thatched shelters, smoke from cooking fires, bullock carts loaded with stones, morning light`
9. `women grinding grain on stone querns, children carrying clay pots of water, camp in background`
10. `a line of bullock carts crossing a dry sandy riverbed, wheels sinking into sand`
11. `Kavin walking through the camp, looking around in awe, labourers glancing at his strange clothes`
12. `foremen measuring stones with knotted ropes, one older man directing with a staff`

**VO:** "I worked it out from the river. This was the Kaveri, wide and brown, the same river that runs past Trichy today. But there was no bridge, no town, just a camp of thousands. Carts brought rock from hills a long way off. Families cooked by the water. The foremen didn't use tape measures; they measured with knotted cord, and the knots were very evenly spaced. Somebody here understood standards. Nobody asked who I was. On a site this big, one more confused man is just another pair of hands."

### Scene 4: The problem (2:00–3:00)

13. `close-up of a hand pushing a wooden stake into wet river sand, the sand collapsing and swallowing it`
14. `Kavin crouching at the water's edge, scooping sand that runs through his fingers`
15. `wide shot of the river splitting downstream into green fields and channels, a dry patch of cracked fields beside them`
16. `an older farmer looking at cracked dry fields, worried expression, shot from behind`

**VO:** "Here was the problem. You can't build on sand. Push in a stake and the river pulls the sand out from under it. Every engineer learns this in first year: you dig down to bedrock, or you drive piles. And there was no bedrock anywhere near the surface. But they needed this. Downstream, half the fields were green and half were cracked. When the floods came, the water ran past the farms and out to sea. When it didn't come, everything died. So the plan, I assumed, was obvious: block the river and store the water. A dam."

### Scene 5: Kavin tries (3:00–5:00)

17. `Kavin drawing a diagram of a modern concrete dam with foundation piles in the wet sand with a stick, labourers gathered around watching`
18. `close-up of the sand diagram, water slowly seeping in and blurring the lines`
19. `the old foreman studying the diagram, then shaking his head slowly, shot over Kavin's shoulder`
20. `Ilai, a teenage girl with a red thread in her hair and a scar on her eyebrow, sitting on a boulder coiling a knotted cord, watching Kavin, slight smile`
21. `Kavin trying to dig a trench in the riverbed with a wooden spade, the trench filling with water and sand as fast as he digs`

**VO:** "So I did what I know. I drew a concrete dam in the sand: piles, a cut-off wall, a spillway. I explained cofferdams, pumps, cement. They watched politely. Then I realised what I was saying. No cement. No steel. No pumps. Even my trench filled with sand faster than I could dig it. My diagram melted in the water before I'd finished drawing it. Everything I knew about building on sand needed a machine that wouldn't exist for 1,700 years."

**VO:** "That's when the girl with the cord spoke. Just one line. *'You came to the wrong side of the river again, Kavin.'* Again. I'd never been here. And I hadn't told anyone my name."

### Scene 6: How they did it (5:00–6:30)

22. `labourers rolling a large unhewn boulder off a raft into the river, it sinks into the sandy bed`
23. `underwater view, murky, the river current scouring sand from beneath a boulder, the boulder slowly settling lower`
24. `a second boulder dropped on top of the first, water swirling`
25. `workers packing wet clay between stones by hand`
26. `wide shot of a long low stone wall forming across the river, water flowing over and around it, splitting into channels`

**Diagram overlay (authored, not AI):** a cross-section showing (1) the stone dropped on sand, (2) the current scouring sand from beneath so it sinks, (3) more stones stacked until they lock together, (4) clay sealing the gaps, (5) a top view of the river split into channels.

**VO:** "They didn't fight the sand. They let the river do the digging. A boulder is dropped in. The current scours the sand out from underneath it, so it sinks. Then they drop another on top, and another, until the stones settle into a mass the river can't move. Clay packed into the gaps seals it. And they never tried to stop the river. The wall is low; water goes over it and around it. Its job is to split the river, sending a share into channels that run out across the delta. It isn't a dam for storing water. It's a weir that steers it. The structure is still there today, and still working."

### Scene 7: Outcome (6:30–7:15)

27. `Kavin, soaked, helping a line of labourers lower a boulder on ropes, straining, focused`
28. `water flowing into a newly opened irrigation channel, the dry farmer kneeling as it reaches his field`
29. `close-up of the brass level lying on the riverbank, its bubble drifting to the centre and glowing`
30. `Kavin looking down at the level, then up at Ilai across the river, she is already walking away`

**VO:** "I'd come to tell them how to build a dam. They didn't need one. I spent three days carrying stone like everyone else, and I learned more than I did in four years of college. When the first channel ran into that farmer's field, the bubble on the level settled dead centre. Level. Problem understood. I looked for the girl, but she was already walking away."

### Scene 8: Paati (7:15–7:45)

31. `evening, Paati on a wooden easy chair on a red-tiled verandah, cool blue light, Kavin sitting on the steps, hair still wet, the brass level between them`
32. `close-up of Paati's hands turning the pages of an old Tamil book`

**VO (Paati):** "Kallanai is real. It's still standing on the Kaveri near Thanjavur, and still feeding the delta. Tradition credits it to Karikala Chola, and that's how most people date it, though historians argue about the exact century. The British rebuilt parts of it in the 1800s, and an engineer named Arthur Cotton studied it and used the idea on other rivers. They called it the Grand Anicut. But the boy carrying stones? That part, kanna, is only a story." *(She smiles as if she knows otherwise.)*

### Scene 9: Cliffhanger (7:45–8:00)

33. `close-up of a red thread tied around the brass level's leg, Kavin's fingers touching it, shocked`
34. `flash cut: a towering granite temple tower under bamboo scaffolding, workers on it, golden afternoon light`

**VO:** "There was a red thread tied to the level. I didn't put it there."

**End card:** *Next: The Stone in the Sky*

## Before each upload

- [ ] Is the era, place and problem new? Has the outcome type changed from the last episode?
- [ ] Has every fact in the VO been checked against at least one real source, with the sources listed in the description?
- [ ] Does the Paati scene say clearly what's documented and what's dramatized?
- [ ] Is the diagram overlay authored (not AI video)?
- [ ] Was the script approved by a human at the outline, fact-check and final-cut checkpoints?
- [ ] Is "Altered or synthetic content" set to Yes in YouTube Studio, with an on-screen AI dramatisation label?
- [ ] Is all music our own ACE-Step generation (prompt + seed saved) or from the YouTube Audio Library? No film music, no artist names in prompts? Did a Private upload pass Content ID?
- [ ] Is the thumbnail an honest image from the episode, with no deities, gore or misleading claims?

## Next steps

- [ ] Update this bible with the research playbook (risk-ordered season, 8–9 min episodes, checkpoints).
- [x] Set up the GPU server: ComfyUI, Z-Image Turbo, Qwen-Image-Edit, Wan 2.2 + LightX2V, RIFE, ACE-Step, Indic Parler-TTS, Whisper, ai-toolkit (2026-11-29).
- [ ] Design and approve Kavin, Paati, Ilai and the brass level; train Kavin's LoRA; design the synthetic voices. *(Kavin reference + LoRA v2 done 2026-11-29; voice shortlist: 6 Indic Parler speakers.)*
- [ ] Produce a 60-second test (Scenes 1 and 2) before committing a full day of GPU time.
- [ ] **Pilot before the season:** produce Episode 1 in full, post it with its 3 Shorts, track for 2 weeks. Continue if average view duration is above 40% and Shorts send viewers to the episode.
