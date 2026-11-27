#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE_NAME="kaguralinux-builder:trixie"
SECRETS_DIR="${ROOT_DIR}/.secrets"
KEY_FILE="${SECRETS_DIR}/kaguralinux-signing-key.asc"
KEYRING_DIR="${ROOT_DIR}/packages/kaguralinux-keyring/usr/share/keyrings"

if ! command -v docker >/dev/null 2>&1; then
  echo "Error: docker CLI not found. Install OrbStack or Docker Desktop." >&2
  exit 1
fi

if [[ -f "${KEY_FILE}" && -f "${KEYRING_DIR}/kaguralinux-archive-keyring.gpg" ]]; then
  echo "==> GPG signing key and keyring already initialized."
  exit 0
fi

echo "==> Ensuring builder container ${IMAGE_NAME}..."
docker build --platform linux/amd64 -t "${IMAGE_NAME}" -f "${ROOT_DIR}/build/Dockerfile.builder" "${ROOT_DIR}/build"

mkdir -p "${SECRETS_DIR}" "${KEYRING_DIR}"
chmod 700 "${SECRETS_DIR}"

echo "==> Generating KaguraLinux APT archive GPG signing key..."
docker run --rm --platform linux/amd64 \
  -v "${SECRETS_DIR}:/secrets" \
  -v "${KEYRING_DIR}:/keyrings" \
  "${IMAGE_NAME}" \
  bash -c '
    set -euo pipefail
    export GNUPGHOME=/tmp/gpg-init
    mkdir -p "${GNUPGHOME}"
    chmod 700 "${GNUPGHOME}"

    cat <<EOF > /tmp/gpg-batch
Key-Type: eddsa
Key-Curve: ed25519
Key-Usage: sign
Name-Real: Hamza Baybars Boyraz
Name-Comment: KaguraLinux Archive Automatic Signing Key
Name-Email: Hazeyn0644@users.noreply.github.com
Expire-Date: 0
%no-protection
%commit
EOF

    gpg --batch --generate-key /tmp/gpg-batch
    gpg --armor --export-secret-keys "Hazeyn0644@users.noreply.github.com" > /secrets/kaguralinux-signing-key.asc
    chmod 600 /secrets/kaguralinux-signing-key.asc

    gpg --export "Hazeyn0644@users.noreply.github.com" > /keyrings/kaguralinux-archive-keyring.gpg
    gpg --armor --export "Hazeyn0644@users.noreply.github.com" > /keyrings/kaguralinux-archive-keyring.asc
  '

chmod 600 "${KEY_FILE}"
echo "==> GPG key initialized. Private key saved to ${KEY_FILE} (keep secret, gitignored)."
