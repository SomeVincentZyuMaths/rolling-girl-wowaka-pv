"""Apply the score's word grouping and audible vowel releases to CTC letter spans."""

import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def word_timings(mora, audio, rate):
    score = json.loads((HERE / "phrasing.json").read_text(encoding="utf8"))
    hop = round(rate * 0.01)
    rms = np.sqrt(
        np.mean(audio[: len(audio) // hop * hop].reshape(-1, hop) ** 2, axis=1)
    )
    rms = np.convolve(rms, np.ones(5) / 5, mode="same")
    word_rows = []
    for row, spans in zip(score, mora, strict=True):
        assert sum(row["mora"]) == len(spans)
        k = 0
        words = []
        for size in row["mora"]:
            words.append([spans[k][0], spans[k + size - 1][1]])
            k += size
        word_rows.append(words)

    # Same vocal rhythm in each refrain. In pass three the recognizer attaches
    # the second entry to the first vowel. Use the two other takes as a timing template.
    for index in (1, 2, 3):
        candidates = [
            word_rows[row][index][0] - score[row]["anchor"] for row in (5, 16)
        ]
        target = int(round(score[22]["anchor"] + np.mean(candidates)))
        if abs(word_rows[22][index][0] - target) > 165:
            word_rows[22][index][0] = target
            dur = np.median(
                [word_rows[row][index][1] - word_rows[row][index][0] for row in (5, 16)]
            )
            word_rows[22][index][1] = target + int(dur)
    # Clip the previously overlong first 'ikkai' at the next onset as well.
    for row_index, words in enumerate(word_rows):
        next_line = (
            word_rows[row_index + 1][0][0]
            if row_index + 1 < len(score)
            else len(audio) * 1000 / rate
        )
        for n, pair in enumerate(words):
            start, end = pair
            limit = int(words[n + 1][0] if n + 1 < len(words) else next_line)
            end = min(end, limit)
            if limit - end <= 200:
                end = limit
            else:
                cursor = round(end / 10)
                ceiling = min(len(rms), round(min(limit, end + 1650) / 10))
                below = 0
                while cursor < ceiling:
                    below = below + 1 if rms[cursor] < 0.034 else 0
                    if below == 9:
                        cursor -= 8
                        break
                    cursor += 1
                end = min(limit, max(end, cursor * 10))
            if end <= start:
                raise ValueError(f"Empty word at {row_index + 1}/{n + 1}")
            pair[1] = end
    return word_rows


def save(path, values):
    path.write_text(
        "[\n"
        + ",\n".join(json.dumps(row, separators=(",", ":")) for row in values)
        + "\n]\n",
        encoding="utf8",
    )
