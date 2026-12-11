"""Align the supplied romaji to a mono vocal stem. No durations are assigned by glyph count."""

import argparse
import re
import subprocess
from pathlib import Path

import numpy as np
import torch
import torchaudio
from wordtiming import save, word_timings

RATE = 16000
STAMP = re.compile(r"^\[(\d+):(\d+(?:\.\d+)?)\](.+)")
# The first verse and the ends of the refrains have instrumental bars after the vocal.
# These are search limits, not authored word boundaries.
VOICE_WINDOW = {1: 9.8, 10: 10.0, 21: 9.3, 27: 4.6}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("vocals", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    base = Path(__file__).resolve().parents[2]
    lrc = next((base / "lyric").glob("*.romaji.lrc"))
    lines = []
    for line in lrc.read_text(encoding="utf-8-sig").splitlines():
        m = STAMP.match(line)
        if m:
            lines.append(
                (60 * int(m[1]) + float(m[2]), re.findall(r"[a-z]+", m[3].lower()))
            )
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(args.vocals),
            "-ar",
            str(RATE),
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    )
    audio = np.frombuffer(pcm, "<f4")
    torch.set_num_threads(5)
    bundle = torchaudio.pipelines.MMS_FA
    model = bundle.get_model(with_star=False).eval()
    tokenize, align = bundle.get_tokenizer(), bundle.get_aligner()
    output = []
    for i, (anchor, syllables) in enumerate(lines):
        next_anchor = lines[i + 1][0] if i + 1 < len(lines) else len(audio) / RATE
        # NetEase labels precede or follow the first consonant by a fraction of a beat.
        start = max(0, anchor - 0.19)
        end = min(next_anchor + 0.045, anchor + VOICE_WINDOW.get(i, 12))
        sample = torch.from_numpy(
            audio[round(start * RATE) : round(end * RATE)].copy()
        )[None]
        sample /= sample.abs().quantile(0.995).clamp(min=0.015)
        with torch.inference_mode():
            features, _ = model(sample)
        spans = align(features[0], tokenize(syllables))
        seconds_per_frame = sample.shape[1] / RATE / features.shape[1]
        timings = []
        for span in spans:
            assert span
            timings.append(
                [
                    round(1000 * (start + span[0].start * seconds_per_frame)),
                    round(1000 * (start + span[-1].end * seconds_per_frame)),
                ]
            )
        output.append(timings)
        print(
            f"{i + 1:02} | {timings[0][0] / 1000:.2f} .. {timings[-1][1] / 1000:.2f} | {len(spans)}",
            flush=True,
        )
    save(args.output, word_timings(output, audio, RATE))


if __name__ == "__main__":
    main()
