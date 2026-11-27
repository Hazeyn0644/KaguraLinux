#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE_NAME="kaguralinux-builder:trixie"
DEB_OUT_DIR="${ROOT_DIR}/out/debs"
APT_OUT_DIR="${ROOT_DIR}/apt-repo"
KEY_FILE="${ROOT_DIR}/.secrets/kaguralinux-signing-key.asc"

"${ROOT_DIR}/build/build-debs.sh"

if [[ ! -f "${KEY_FILE}" ]]; then
  echo "Error: Private GPG key not found at ${KEY_FILE}" >&2
  exit 1
fi

mkdir -p "${APT_OUT_DIR}"

echo "==> Generating GPG-signed static APT repository in ${APT_OUT_DIR}..."
docker run --rm --platform linux/amd64 \
  -v "${DEB_OUT_DIR}:/debs:ro" \
  -v "${KEY_FILE}:/tmp/signing-key.asc:ro" \
  -v "${APT_OUT_DIR}:/out-apt" \
  "${IMAGE_NAME}" \
  bash -c '
    set -euo pipefail
    export GNUPGHOME=/tmp/gnupg-apt
    mkdir -p "${GNUPGHOME}"
    chmod 700 "${GNUPGHOME}"
    gpg --batch --import /tmp/signing-key.asc

    APT_WORK=/tmp/apt-work
    rm -rf "${APT_WORK}"
    mkdir -p "${APT_WORK}/conf"

    cat <<EOF > "${APT_WORK}/conf/distributions"
Origin: KaguraLinux
Label: KaguraLinux Official Repository
Codename: osakitasann
Suite: stable
Version: 1.0
Architectures: amd64 i386
Components: main
Description: Official APT repository for KaguraLinux by Hamza Baybars Boyraz (Hazeyn0644)
SignWith: yes
EOF

    for deb in /debs/*.deb; do
      reprepro -b "${APT_WORK}" includedeb osakitasann "${deb}"
    done

    rm -rf /out-apt/dists /out-apt/pool
    cp -a "${APT_WORK}/dists" /out-apt/
    cp -a "${APT_WORK}/pool" /out-apt/
    gpg --armor --export "Hazeyn0644@users.noreply.github.com" > /out-apt/KEY.gpg
    touch /out-apt/.nojekyll
  '

echo "==> Static APT repository ready at ${APT_OUT_DIR}"
ls -la "${APT_OUT_DIR}"
