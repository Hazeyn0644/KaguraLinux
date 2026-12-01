#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE_NAME="kaguralinux-builder:trixie"
DEB_OUT_DIR="${ROOT_DIR}/out/debs"
CHROOT_PKG_DIR="${ROOT_DIR}/config/packages.chroot"

if ! command -v docker >/dev/null 2>&1; then
  echo "Error: docker CLI not found. Install OrbStack or Docker Desktop." >&2
  exit 1
fi

KEYRING_FILE="${ROOT_DIR}/packages/kaguralinux-keyring/usr/share/keyrings/kaguralinux-archive-keyring.gpg"
if [[ ! -f "${KEYRING_FILE}" ]]; then
  "${ROOT_DIR}/build/init-gpg.sh"
fi

echo "==> Ensuring builder container ${IMAGE_NAME}..."
docker build --platform linux/amd64 -t "${IMAGE_NAME}" -f "${ROOT_DIR}/build/Dockerfile.builder" "${ROOT_DIR}/build"

mkdir -p "${DEB_OUT_DIR}" "${CHROOT_PKG_DIR}"
rm -f "${DEB_OUT_DIR}"/*.deb "${CHROOT_PKG_DIR}"/*.deb

echo "==> Building .deb packages inside amd64 container..."
docker run --rm --platform linux/amd64 \
  -v "${ROOT_DIR}/packages:/src-packages:ro" \
  -v "${DEB_OUT_DIR}:/out-debs" \
  "${IMAGE_NAME}" \
  bash -c '
    set -euo pipefail
    STAGE=/tmp/deb-stage
    rm -rf "${STAGE}"
    mkdir -p "${STAGE}"

    for pkg_dir in /src-packages/*; do
      [ -d "${pkg_dir}/DEBIAN" ] || continue
      pkg_name="$(basename "${pkg_dir}")"
      target="${STAGE}/${pkg_name}"
      cp -a "${pkg_dir}" "${target}"

      find "${target}" -type d -exec chmod 0755 {} +
      find "${target}" -type f -exec chmod 0644 {} +

      for exec_dir in "${target}/usr/bin" "${target}/usr/sbin" "${target}/usr/local/bin" "${target}/usr/lib/kaguralinux" "${target}/usr/lib/kagura-store" "${target}/usr/lib/kagura-control" "${target}/usr/lib/kagura-greeter"; do
        if [ -d "${exec_dir}" ]; then
          find "${exec_dir}" -type f -exec chmod 0755 {} +
        fi
      done
      for maint_script in postinst preinst postrm prerm; do
        if [ -f "${target}/DEBIAN/${maint_script}" ]; then
          chmod 0755 "${target}/DEBIAN/${maint_script}"
        fi
      done

      dpkg-deb --build --root-owner-group "${target}" /out-debs
    done
  '

for deb in "${DEB_OUT_DIR}"/*.deb; do
  case "$(basename "${deb}")" in
    kagura-profile-*.deb|kagura-guard_*.deb)
      continue
      ;;
  esac
  cp -f "${deb}" "${CHROOT_PKG_DIR}/"
done
echo "==> Built packages:"
ls -lh "${DEB_OUT_DIR}"/*.deb
