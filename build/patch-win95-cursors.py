#!/usr/bin/env python3
"""Generate 32-bit ARGB repaired Windows 95 cursor themes from Chicago95.

Upstream Chicago95_Animated_Hourglass_Cursors and Chicago95_Standard_Cursors
only contain 1-2 pure opaque colors (#000000 / #FFFFFF, alpha 0 or 255), which
causes Xorg/QEMU/SPICE/UTM to fall back to the glitched 1-bit monochrome cursor
path (SPICE_CURSOR_TYPE_MONO). Patching 3 opaque pixels per image chunk with
imperceptible partial-alpha ARGB values forces the clean 32-bit ARGB path.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

XCUR_MAGIC = b"Xcur"
XCUR_IMAGE_TYPE = 0xFFFD0002

REPO_URL = "https://github.com/grassmunk/Chicago95.git"
CHICAGO95_COMMIT = "5da19b8b1e2a886ebf6628403023d5fac3acc3ee"
ROOT_DIR = Path(__file__).resolve().parent.parent
ICONS_OUT_DIR = ROOT_DIR / "packages" / "kaguralinux-base" / "usr" / "share" / "icons"

THEMES = (
    (
        "Cursors/Chicago95_Animated_Hourglass_Cursors",
        "Chicago95_Animated_Hourglass",
        "Chicago 95 Animated Hourglass",
        "Repaired 32-bit ARGB Windows 95 Animated Hourglass cursor theme for KaguraLinux",
    ),
    (
        "Cursors/Chicago95_Standard_Cursors",
        "Chicago95_Standard",
        "Chicago 95 Standard",
        "Repaired 32-bit ARGB Windows 95 Standard cursor theme for KaguraLinux",
    ),
)


def _patch_pixel(b: int, g: int, r: int, slot: int) -> tuple[int, int, int, int]:
    """Return a premultiplied BGRA tuple with imperceptible partial alpha."""
    if slot == 0:
        if (r, g, b) == (255, 255, 255):
            return (254, 254, 254, 254)
        return (
            min(b, 253) if b else 1,
            min(g, 253) if g else 1,
            min(r, 253) if r else 1,
            254,
        )
    if slot == 1:
        if (r, g, b) == (255, 255, 255):
            return (254, 253, 253, 254)
        return (
            min(b, 252) if b else 1,
            min(g, 252) if g else 1,
            min(r, 252) if r else 2,
            254,
        )
    if (r, g, b) == (255, 255, 255):
        return (253, 252, 253, 253)
    return (
        min(b, 252) if b else 1,
        min(g, 252) if g else 2,
        min(r, 252) if r else 1,
        253,
    )


def patch_xcursor_bytes(data: bytes, label: str) -> bytes:
    """Patch all IMAGE chunks in an Xcursor binary buffer and validate ARGB invariants."""
    if len(data) < 16 or data[:4] != XCUR_MAGIC:
        raise ValueError(f"{label}: not an Xcursor file")

    hdr, _ver, ntoc = struct.unpack_from("<III", data, 4)
    if hdr < 16 or len(data) < 16 + ntoc * 12:
        raise ValueError(f"{label}: malformed Xcursor header/TOC")

    buf = bytearray(data)
    for i in range(ntoc):
        ctype, _sub, pos = struct.unpack_from("<III", data, 16 + i * 12)
        if ctype != XCUR_IMAGE_TYPE:
            raise ValueError(f"{label}: unexpected non-IMAGE chunk type 0x{ctype:08x}")
        if pos + 36 > len(data):
            raise ValueError(f"{label}: truncated IMAGE header at {pos}")

        chdr, ct, _csub, _cver, w, h, _xh, _yh, _delay = struct.unpack_from(
            "<IIIIIIIII", data, pos
        )
        if chdr != 36 or ct != XCUR_IMAGE_TYPE:
            raise ValueError(f"{label}: invalid IMAGE chunk header at {pos}")

        px_start = pos + 36
        px_end = px_start + w * h * 4
        if px_end > len(data):
            raise ValueError(f"{label}: truncated pixel payload at {pos}")

        opaque_indices = [
            j for j in range(w * h) if buf[px_start + j * 4 + 3] == 255
        ]
        for slot, px_idx in enumerate(opaque_indices[:3]):
            off = px_start + px_idx * 4
            b, g, r, _a = buf[off : off + 4]
            nb, ng, nr, na = _patch_pixel(b, g, r, slot)
            buf[off : off + 4] = bytes((nb, ng, nr, na))

        has_partial_alpha = False
        colors: set[tuple[int, int, int, int]] = set()
        for j in range(w * h):
            off = px_start + j * 4
            b, g, r, a = buf[off : off + 4]
            if r > a or g > a or b > a:
                raise ValueError(
                    f"{label}: non-premultiplied pixel {(r, g, b, a)} at chunk {i}"
                )
            if 0 < a < 255:
                has_partial_alpha = True
            if a > 0:
                colors.add((r, g, b, a))

        if opaque_indices and not has_partial_alpha:
            raise ValueError(f"{label}: chunk {i} missing partial-alpha pixel")
        if len(opaque_indices) >= 3 and len(colors) < 3:
            raise ValueError(
                f"{label}: chunk {i} has only {len(colors)} non-transparent colors"
            )

    return bytes(buf)


def build_theme(src_dir: Path, out_dir: Path, theme_name: str, comment: str) -> None:
    """Patch one cursor theme into out_dir, deduplicating identical files via symlinks."""
    src_cursors = src_dir / "cursors"
    if not src_cursors.is_dir():
        raise FileNotFoundError(f"Missing cursors directory: {src_cursors}")

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_cursors = out_dir / "cursors"
    out_cursors.mkdir(parents=True, exist_ok=True)

    (out_dir / "index.theme").write_text(
        f"[Icon Theme]\nName={theme_name}\nComment={comment}\n",
        encoding="utf-8",
    )
    (out_dir / "cursor.theme").write_text(
        f"[Icon Theme]\nInherits={out_dir.name}\n",
        encoding="utf-8",
    )

    seen_hashes: dict[str, str] = {}
    entries = sorted(os.listdir(src_cursors))
    for name in entries:
        src_path = src_cursors / name
        resolved = Path(os.path.realpath(src_path))
        if not resolved.is_file():
            raise FileNotFoundError(f"Broken or missing source cursor: {src_path}")

        patched = patch_xcursor_bytes(resolved.read_bytes(), f"{out_dir.name}/{name}")
        digest = hashlib.sha256(patched).hexdigest()
        dest_path = out_cursors / name
        canonical = seen_hashes.get(digest)
        if canonical is None:
            dest_path.write_bytes(patched)
            seen_hashes[digest] = name
        else:
            os.symlink(canonical, dest_path)

    # Verify entry count and symlinks
    out_entries = sorted(os.listdir(out_cursors))
    if len(out_entries) != len(entries):
        raise RuntimeError(
            f"{out_dir.name}: expected {len(entries)} entries, got {len(out_entries)}"
        )
    broken = [
        n for n in out_entries if not os.path.exists(out_cursors / n)
    ]
    if broken:
        raise RuntimeError(f"{out_dir.name}: broken symlinks: {broken}")

    print(
        f"Built {out_dir.name}: {len(out_entries)} cursors "
        f"({len(seen_hashes)} unique files, {len(out_entries) - len(seen_hashes)} symlinks)"
    )


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="kagura-c95-") as tmp:
        repo_dir = Path(tmp) / "Chicago95"
        subprocess.run(
            [
                "git",
                "clone",
                "--depth",
                "1",
                "--filter=blob:none",
                "--sparse",
                REPO_URL,
                str(repo_dir),
            ],
            check=True,
        )
        # The shallow clone starts at the upstream default branch HEAD, which
        # may move beyond our pinned revision. Fetch the exact commit explicitly
        # so the build remains reproducible even after upstream advances.
        subprocess.run(
            [
                "git",
                "-C",
                str(repo_dir),
                "fetch",
                "--depth",
                "1",
                "origin",
                CHICAGO95_COMMIT,
            ],
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(repo_dir), "checkout", "--detach", "FETCH_HEAD"],
            check=True,
        )
        subprocess.run(
            [
                "git",
                "-C",
                str(repo_dir),
                "sparse-checkout",
                "set",
                *[src_rel for src_rel, *_ in THEMES],
            ],
            check=True,
        )

        ICONS_OUT_DIR.mkdir(parents=True, exist_ok=True)
        for src_rel, dest_name, title, comment in THEMES:
            build_theme(repo_dir / src_rel, ICONS_OUT_DIR / dest_name, title, comment)


if __name__ == "__main__":
    main()
