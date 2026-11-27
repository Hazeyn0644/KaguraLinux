FROM debian:trixie

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    dosfstools \
    dpkg-dev \
    git \
    gnupg \
    grub-efi-amd64-bin \
    grub-efi-ia32-bin \
    grub-pc-bin \
    isolinux \
    live-build \
    mtools \
    python3-pil \
    reprepro \
    squashfs-tools \
    syslinux-common \
    xorriso \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
