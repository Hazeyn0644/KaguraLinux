#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE_NAME="kaguralinux-builder:trixie"
OUT_DIR="${ROOT_DIR}/out"

if ! command -v docker >/dev/null 2>&1; then
  echo "Error: docker CLI not found. Install OrbStack (brew install --cask orbstack) or Docker Desktop." >&2
  exit 1
fi

"${ROOT_DIR}/build/build-debs.sh"

echo "==> Building container image ${IMAGE_NAME}..."
docker build --platform linux/amd64 -t "${IMAGE_NAME}" -f "${ROOT_DIR}/build/Dockerfile.builder" "${ROOT_DIR}/build"

mkdir -p "${OUT_DIR}"

echo "==> Running live-build inside amd64 container (native Linux filesystem)..."
docker run --rm --privileged --platform linux/amd64 \
  -v "${ROOT_DIR}/config:/src-config:ro" \
  -v "${OUT_DIR}:/out" \
  "${IMAGE_NAME}" \
  bash -c '
    set -euo pipefail
    mkdir -p /var/tmp/kagura-work/config /var/tmp/kagura-work/auto
    cp -a /src-config/auto/. /var/tmp/kagura-work/auto/
    cp -a /src-config/. /var/tmp/kagura-work/config/
    rm -rf /var/tmp/kagura-work/config/auto
    cd /var/tmp/kagura-work
    export MKSQUASHFS_OPTIONS="-comp zstd -Xcompression-level 19 -b 1048576"
    lb clean --purge || true
    lb config
    lb build
    ISO_FILE=$(ls -1 *.iso | head -n 1)
    cp -f "${ISO_FILE}" /out/kaguralinux-trixie-amd64.iso
    cd /out
    sha256sum kaguralinux-trixie-amd64.iso > kaguralinux-trixie-amd64.iso.sha256
  '

echo "==> Done! ISO available at ${OUT_DIR}/kaguralinux-trixie-amd64.iso"
