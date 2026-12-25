#!/usr/bin/env python3
"""Generate procedurally synthesized 90s retro synth/chime WAV files for kagura-sounds."""

import math
from pathlib import Path
import struct
import wave

SAMPLE_RATE = 44100
OUT_DIR = Path(__file__).resolve().parent.parent / "packages" / "kagura-sounds" / "usr" / "share" / "sounds" / "kaguralinux"


def synth_note(freq: float, start: float, dur: float, amp: float, samples: list[float]) -> None:
    """Add a warm FM-tinged retro chime note into the sample buffer."""
    i0 = int(start * SAMPLE_RATE)
    total = int(dur * SAMPLE_RATE)
    for i in range(total):
        idx = i0 + i
        if idx >= len(samples):
            break
        t = i / SAMPLE_RATE
        attack = min(1.0, t / 0.018)
        decay = math.exp(-3.4 * t / max(dur, 0.1))
        env = attack * decay
        fm = 0.25 * math.sin(2.0 * math.pi * (freq * 2.0) * t) * math.exp(-5.0 * t)
        val = math.sin(2.0 * math.pi * freq * t + fm) + 0.32 * math.sin(2.0 * math.pi * (freq * 1.5) * t) * math.exp(-4.0 * t)
        samples[idx] += amp * env * val


def write_wav(path: Path, duration: float, notes: list[tuple[float, float, float, float]]) -> None:
    """Synthesize a list of (freq, start_s, dur_s, amp) tuples and save as 16-bit mono WAV."""
    buf = [0.0] * int(duration * SAMPLE_RATE)
    for freq, start, dur, amp in notes:
        synth_note(freq, start, dur, amp, buf)

    peak = max((abs(x) for x in buf), default=1.0)
    scale = min(1.0, 0.85 / max(peak, 1e-6))

    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for x in buf:
            sample = max(-32767, min(32767, int(x * scale * 32767)))
            frames.extend(struct.pack("<h", sample))
        wf.writeframes(bytes(frames))


def main() -> None:
    # 1. Startup: warm ascending Cmaj9 arpeggio + pad
    write_wav(
        OUT_DIR / "startup.wav",
        2.0,
        [
            (261.63, 0.00, 1.85, 0.22),  # C4 pad
            (523.25, 0.00, 0.85, 0.30),  # C5
            (659.25, 0.16, 0.85, 0.30),  # E5
            (783.99, 0.32, 0.95, 0.32),  # G5
            (987.77, 0.48, 1.15, 0.30),  # B5
            (1174.66, 0.66, 1.30, 0.34), # D6
        ],
    )
    # 2. Shutdown: gentle descending resolution
    write_wav(
        OUT_DIR / "shutdown.wav",
        1.45,
        [
            (987.77, 0.00, 0.55, 0.30),  # B5
            (783.99, 0.22, 0.55, 0.28),  # G5
            (659.25, 0.44, 0.65, 0.28),  # E5
            (523.25, 0.68, 0.75, 0.32),  # C5
        ],
    )
    # 3. Notify: clean 2-tone chime
    write_wav(
        OUT_DIR / "notify.wav",
        0.35,
        [
            (880.00, 0.00, 0.16, 0.32),
            (1174.66, 0.09, 0.25, 0.34),
        ],
    )
    # 4. Error: soft retro chord
    write_wav(
        OUT_DIR / "error.wav",
        0.38,
        [
            (220.00, 0.00, 0.34, 0.32),
            (261.63, 0.00, 0.34, 0.28),
            (311.13, 0.00, 0.34, 0.26),
        ],
    )
    print(f"Generated 4 retro WAV files in {OUT_DIR}")


if __name__ == "__main__":
    main()
