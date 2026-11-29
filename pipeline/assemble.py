"""Stage 3: clips -> one scene video (crossfades, title cards, subtitles, AI label).

    python assemble.py shots/ep01_opening_test.json
Writes outputs/<name>/<name>.mp4. Picture: PyAV + Pillow + NumPy. Sound (optional): VO + ducked music,
loudness-normalised with ffmpeg (imageio-ffmpeg binary). Run with pipeline/.venv.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import av
import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

FPS = 16
XFADE = 8  # frames (0.5 s) of crossfade between shots
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LABEL = "AI dramatisation"


def read_clip(path: Path) -> list[np.ndarray]:
    with av.open(str(path)) as c:
        return [f.to_ndarray(format="rgb24") for f in c.decode(video=0)]


def card(text: str, size: tuple[int, int], frames: int) -> list[np.ndarray]:
    w, h = size
    font = ImageFont.truetype(FONT_BOLD, 72)
    out = []
    for i in range(frames):
        a = min(1.0, i / 6, (frames - 1 - i) / 6)  # fade in/out
        im = Image.new("RGB", size, "black")
        d = ImageDraw.Draw(im)
        tw = d.textlength(text, font=font)
        g = int(235 * a)
        d.text(((w - tw) / 2, h / 2 - 40), text, font=font, fill=(g, int(g * 0.9), int(g * 0.75)))
        out.append(np.asarray(im))
    return out


def overlay(frame: np.ndarray, subtitle: str | None, lower_third: str | None) -> np.ndarray:
    im = Image.fromarray(frame).convert("RGBA")
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    w, h = im.size
    # Permanent disclosure label (series rule)
    f_lab = ImageFont.truetype(FONT, 20)
    lw = d.textlength(LABEL, font=f_lab)
    d.rounded_rectangle([w - lw - 36, 20, w - 16, 54], radius=6, fill=(0, 0, 0, 140))
    d.text((w - lw - 26, 25), LABEL, font=f_lab, fill=(255, 255, 255, 230))
    if lower_third:
        f_lt = ImageFont.truetype(FONT_BOLD, 30)
        d.rectangle([40, h - 190, 60 + d.textlength(lower_third, font=f_lt), h - 140], fill=(0, 0, 0, 150))
        d.text((50, h - 185), lower_third, font=f_lt, fill=(240, 225, 190, 255))
    if subtitle:
        f_sub = ImageFont.truetype(FONT, 30)
        lines, cur = [], ""
        for word in subtitle.split():  # wrap to the frame width
            trial = f"{cur} {word}".strip()
            if d.textlength(trial, font=f_sub) > w - 160 and cur:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        lines.append(cur)
        for j, line in enumerate(lines):
            y = h - 44 - 42 * (len(lines) - j)
            sw = d.textlength(line, font=f_sub)
            d.rounded_rectangle([(w - sw) / 2 - 16, y - 6, (w + sw) / 2 + 16, y + 40], radius=8, fill=(0, 0, 0, 160))
            d.text(((w - sw) / 2, y), line, font=f_sub, fill=(255, 255, 255, 255))
    return np.asarray(Image.alpha_composite(im, layer).convert("RGB"))


def place_vo(shotlist: dict, root: Path, voice: str, span: dict, fps: int) -> tuple[list, list]:
    """VO blocks start shortly after their first shot begins. Returns (audio placements, subtitle cues)."""
    placements, cues = [], []
    for n, block in enumerate(shotlist.get("vo", []), start=1):
        wav, sr = sf.read(root / "vo" / voice / f"vo{n}.wav", dtype="float32")
        t0 = span[block["shots"][0]][0] / fps + block.get("offset", 0.4)
        placements.append((t0, wav, sr))
        sents = [s for s in re.split(r"(?<=[.!?])\s+", block["text"]) if s.strip()]
        words = [len(s.split()) for s in sents]
        dur, t = len(wav) / sr, t0
        for s, w in zip(sents, words):  # subtitle timing follows the spoken audio, weighted by words
            d = dur * w / sum(words)
            cues.append((t, t + d, s))
            t += d
    return placements, cues


def mix_audio(total_s: float, placements: list, music: Path | None, out_wav: Path, sr: int = 48000) -> None:
    vo = np.zeros(int(total_s * sr), dtype=np.float32)
    for t0, wav, wsr in placements:
        wav = wav.mean(1) if wav.ndim > 1 else wav
        n = int(len(wav) * sr / wsr)
        wav = np.interp(np.linspace(0, len(wav) - 1, n), np.arange(len(wav)), wav).astype(np.float32)
        i = int(t0 * sr)
        vo[i:i + n] += wav[: max(0, len(vo) - i)]
    mix = vo.copy()
    if music:
        m, msr = sf.read(music, dtype="float32")
        m = m.mean(1) if m.ndim > 1 else m
        m = np.interp(np.linspace(0, len(m) - 1, int(len(m) * sr / msr)), np.arange(len(m)), m).astype(np.float32)
        m = np.resize(m, len(vo))  # loop/trim to length
        # Ducking: music sits at -16 dB, dips a further 8 dB while the voice is speaking.
        env = np.convolve(np.abs(vo), np.ones(int(0.3 * sr)) / int(0.3 * sr), mode="same")
        duck = np.where(env > 0.01, 10 ** (-8 / 20), 1.0)
        duck = np.convolve(duck, np.ones(int(0.25 * sr)) / int(0.25 * sr), mode="same")  # smooth the dips
        fade = np.minimum(1, np.minimum(np.arange(len(m)) / (1.5 * sr), (len(m) - np.arange(len(m))) / (2.5 * sr)))
        mix += m / (np.abs(m).max() + 1e-9) * 10 ** (-16 / 20) * duck * fade
    sf.write(out_wav, mix, sr)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("shotlist")
    ap.add_argument("--clips", default="clips", help="clips (16 fps) or clips32 (RIFE)")
    ap.add_argument("--fps", type=int, default=16)
    ap.add_argument("--voice", help="speaker folder under outputs/<name>/vo/")
    ap.add_argument("--music", help="music file (flac/wav)")
    ap.add_argument("--out", help="output file name")
    args = ap.parse_args()
    fps = args.fps
    xfade = fps // 2
    shotlist = json.loads(Path(args.shotlist).read_text())
    root = Path(__file__).parent / "outputs" / Path(args.shotlist).stem
    shots = shotlist["shots"]
    ids = [s["id"] for s in shots]
    clips = {sid: read_clip(root / args.clips / f"shot{sid:02d}.mp4") for sid in ids}
    size = clips[ids[0]][0].shape[1::-1]

    # 1. Lay shots on a timeline (crossfade, or a hard cut where the shot list says so).
    timeline: list[np.ndarray] = []
    span: dict[int, tuple[int, int]] = {}
    cards_after = {c["after_shot"]: c for c in shotlist.get("cards", []) if "after_shot" in c}
    for i, shot in enumerate(shots):
        sid, frames = shot["id"], clips[shot["id"]]
        start = len(timeline)
        soft = timeline and ids[i - 1] not in cards_after and shot.get("transition", "crossfade") == "crossfade"
        if soft:
            start -= xfade
            for k in range(xfade):
                a = (k + 1) / (xfade + 1)
                timeline[start + k] = (timeline[start + k] * (1 - a) + frames[k] * a).astype(np.uint8)
            timeline.extend(frames[xfade:])
        else:
            timeline.extend(frames)
        span[sid] = (start, len(timeline))
        if sid in cards_after:
            timeline.extend(card(cards_after[sid]["text"], size, int(cards_after[sid]["seconds"] * fps)))

    # 2. Subtitles: from the VO timing if we have a voice, else spread over the shots.
    subs = [None] * len(timeline)
    placements = []
    if args.voice:
        placements, cues = place_vo(shotlist, root, args.voice, span, fps)
        for t0, t1, line in cues:
            for f in range(int(t0 * fps), min(int(t1 * fps), len(timeline))):
                subs[f] = line
    else:
        for group in shotlist.get("subtitles", []):
            a, b = span[group["shots"][0]][0], span[group["shots"][1]][1]
            words = [len(l.split()) for l in group["lines"]]
            pos = a
            for line, n in zip(group["lines"], words):
                end = pos + round((b - a) * n / sum(words))
                for f in range(pos, min(end, b)):
                    subs[f] = line
                pos = end
    lower = [None] * len(timeline)
    for c in shotlist.get("cards", []):
        if "lower_third" in c:
            a, b = span[c["on_shot"]]
            for f in range(a + fps, min(b, a + 4 * fps)):  # seconds 1-4 of the shot
                lower[f] = c["lower_third"]

    # 3. Overlay text and encode the picture.
    name = args.out or f"{Path(args.shotlist).stem}.mp4"
    silent = root / ("_silent_" + name)
    with av.open(str(silent), "w") as c:
        s = c.add_stream("libx264", rate=fps)
        s.width, s.height = size
        s.pix_fmt = "yuv420p"
        s.options = {"crf": "18"}
        for i, fr in enumerate(timeline):
            for p in s.encode(av.VideoFrame.from_ndarray(overlay(fr, subs[i], lower[i]), format="rgb24")):
                c.mux(p)
        for p in s.encode():
            c.mux(p)
    total_s = len(timeline) / fps
    dest = root / name
    if not (placements or args.music):
        silent.rename(dest)
        print(f"{dest}  {total_s:.1f}s (no audio)")
        return

    # 4. Audio: VO + ducked music, loudness-normalised to -14 LUFS (YouTube's target), muxed with ffmpeg.
    mix = root / "_mix.wav"
    mix_audio(total_s, placements, Path(args.music) if args.music else None, mix)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(mix),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", str(dest)], check=True)
    silent.unlink(); mix.unlink()
    print(f"{dest}  {total_s:.1f}s  voice={args.voice} music={args.music}")


if __name__ == "__main__":
    main()
