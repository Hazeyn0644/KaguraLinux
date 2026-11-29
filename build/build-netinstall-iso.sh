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

echo "==> Running KaguraLinux NetInstall live-build inside amd64 container..."
docker run --rm --privileged --platform linux/amd64 \
  -v "${ROOT_DIR}/netinstall:/src-netinstall:ro" \
  -v "${ROOT_DIR}/config:/src-config:ro" \
  -v "${ROOT_DIR}/out/debs:/src-debs:ro" \
  -v "${ROOT_DIR}/docs/netinstall/groups.yaml:/src-groups:ro" \
  -v "${OUT_DIR}:/out" \
  "${IMAGE_NAME}" \
  bash -c '
    set -euo pipefail
    WORK=/var/tmp/kagura-netinstall-work
    rm -rf "${WORK}"
    mkdir -p "${WORK}/auto" "${WORK}/config"
    cp -a /src-netinstall/auto/. "${WORK}/auto/"
    cp -a /src-netinstall/. "${WORK}/config/"
    rm -rf "${WORK}/config/auto"

    mkdir -p "${WORK}/config/bootloaders-assets"
    cp -f /src-config/bootloaders-assets/splash.png "${WORK}/config/bootloaders-assets/splash.png"

    mkdir -p "${WORK}/config/includes.chroot/etc/calamares/branding" \
             "${WORK}/config/includes.chroot/etc/skel" \
             "${WORK}/config/includes.chroot/etc/default" \
             "${WORK}/config/includes.chroot/etc/lightdm"
    cp -a /src-config/includes.chroot/etc/calamares/branding/kaguralinux "${WORK}/config/includes.chroot/etc/calamares/branding/"
    cp -a /src-config/includes.chroot/etc/skel/. "${WORK}/config/includes.chroot/etc/skel/"
    cp -f /src-config/includes.chroot/etc/default/zramswap "${WORK}/config/includes.chroot/etc/default/zramswap"
    cp -a /src-config/includes.chroot/etc/lightdm/. "${WORK}/config/includes.chroot/etc/lightdm/"

    cp -f /src-groups "${WORK}/config/includes.chroot/etc/calamares/netinstall-fallback.yaml"

    mkdir -p "${WORK}/config/packages.chroot"
    cp -f /src-debs/kaguralinux-keyring_*.deb "${WORK}/config/packages.chroot/"

    cd "${WORK}"
    export MKSQUASHFS_OPTIONS="-b 1048576 -Xbcj x86"
    lb clean --purge || true
    lb config
    lb build

    ISO_FILE=$(ls -1 *.iso | head -n 1)
    cp -f "${ISO_FILE}" /out/kaguralinux-netinstall-amd64.iso
    cd /out
    sha256sum kaguralinux-netinstall-amd64.iso > kaguralinux-netinstall-amd64.iso.sha256
    chmod 0644 kaguralinux-netinstall-amd64.iso kaguralinux-netinstall-amd64.iso.sha256
    ls -lh kaguralinux-netinstall-amd64.iso kaguralinux-netinstall-amd64.iso.sha256
  '

echo "==> Done! NetInstall ISO available at ${OUT_DIR}/kaguralinux-netinstall-amd64.iso"
