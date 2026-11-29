#!/usr/bin/env bash
set -euo pipefail

DRY_RUN=0
if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN=1
  shift
fi

VERSION="${1:-}"
CODENAME="${2:-Osakitasann}"

if [[ -z "${VERSION}" || ! "${VERSION}" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "Usage: $0 [--dry-run] <MAJOR.MINOR.PATCH> [Codename]" >&2
  exit 2
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

python3 - "${ROOT_DIR}" "${VERSION}" "${CODENAME}" "${DRY_RUN}" <<'PYEOF'
import os
import re
import sys

root, ver, codename, dry_str = sys.argv[1:5]
dry = dry_str == "1"
codename_low = codename.lower()

targets = [
    (
        "packages/kaguralinux-base/DEBIAN/control",
        lambda s: re.sub(r"^Version:\s*\S+", f"Version: {ver}", s, count=1, flags=re.M),
    ),
    (
        "packages/kaguralinux-base/usr/share/kaguralinux/os-release",
        lambda s: re.sub(
            r'^VERSION="[^"]+"',
            f'VERSION="{ver} ({codename})"',
            re.sub(
                r'^VERSION_ID="[^"]+"',
                f'VERSION_ID="{ver}"',
                re.sub(r'^PRETTY_NAME="[^"]+"', f'PRETTY_NAME="KaguraLinux {ver} ({codename})"', s, count=1, flags=re.M),
                count=1,
                flags=re.M,
            ),
            count=1,
            flags=re.M,
        ),
    ),
    (
        "packages/kaguralinux-base/usr/share/kaguralinux/lsb-release",
        lambda s: re.sub(
            r'^DISTRIB_DESCRIPTION="[^"]+"',
            f'DISTRIB_DESCRIPTION="KaguraLinux {ver} ({codename}) - Created by Hamza Baybars Boyraz (Hazeyn0644)"',
            re.sub(
                r"^DISTRIB_CODENAME=\S+",
                f"DISTRIB_CODENAME={codename_low}",
                re.sub(r"^DISTRIB_RELEASE=\S+", f"DISTRIB_RELEASE={ver}", s, count=1, flags=re.M),
                count=1,
                flags=re.M,
            ),
            count=1,
            flags=re.M,
        ),
    ),
    (
        "packages/kaguralinux-base/usr/share/kaguralinux/motd",
        lambda s: re.sub(
            r"KaguraLinux\s+[0-9]+\.[0-9]+\.[0-9]+\s+\([^)]+\)",
            f"KaguraLinux {ver} ({codename})",
            s,
            count=1,
        ),
    ),
    (
        "config/includes.chroot/etc/calamares/branding/kaguralinux/branding.desc",
        lambda s: re.sub(
            r"^(\s*shortVersionedName:\s*).+$",
            rf"\g<1>KaguraLinux {ver}",
            re.sub(
                r"^(\s*versionedName:\s*).+$",
                rf"\g<1>KaguraLinux {ver} ({codename})",
                re.sub(
                    r"^(\s*shortVersion:\s*).+$",
                    rf"\g<1>{ver}",
                    re.sub(r"^(\s*version:\s*).+$", rf"\g<1>{ver} ({codename})", s, count=1, flags=re.M),
                    count=1,
                    flags=re.M,
                ),
                count=1,
                flags=re.M,
            ),
            count=1,
            flags=re.M,
        ),
    ),
]

for rel, fn in targets:
    path = os.path.join(root, rel)
    orig = open(path, "r", encoding="utf-8").read()
    updated = fn(orig)
    if orig == updated:
        raise RuntimeError(f"Pattern did not match in {rel}")
    if dry:
        print(f"[DRY-RUN] {rel}: OK")
        for line in updated.splitlines():
            if any(k in line for k in (ver, codename, codename_low, "Version:", "shortVersion")):
                print(f"  -> {line}")
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"Updated {rel} -> {ver} ({codename})")
PYEOF
