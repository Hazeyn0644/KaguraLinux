# KaguraLinux

**KaguraLinux 1.0 (*Osakitasann*)** is a lightweight, Debian-based (`trixie`) Linux distribution inspired by **Kagura** (*Azumanga Daioh*), created by **Hamza Baybars Boyraz (`Hazeyn0644`)**.

Designed to run smoothly from **Intel Core 2 Duo** machines (2–4 GB RAM, Legacy BIOS) up to modern **UEFI / NVMe / Wi-Fi 6E+** systems, KaguraLinux combines a **1990s Windows + Y2K / Skeuomorphism / Web 1.0** aesthetic with practical low-resource optimizations.

---

## Features / Özellikler

- **Wide Hardware Range**: Supports `x86_64-v1` (Core 2 Duo) up to modern hardware with `non-free-firmware`, `zram-tools` (`zstd`), and `earlyoom` (idle RAM under ~450 MB).
- **Hybrid BIOS & UEFI Boot**: Boots on Legacy BIOS (ISOLINUX) and UEFI (`amd64` / `ia32` GRUB2).
- **90s Windows & Y2K Desktop**: Xfce + Chicago95 theme, Windows 2000 single bottom taskbar, non-composited rendering (`use_compositing=false`), Audacious, and Firefox ESR.
- **Built-in Native Tools**:
  - `kagura-welcome`: Pardus-style onboarding wizard for personalization, Synaptic software management, and support.
  - `kagura-about`: Windows 2000-style *System Properties* dialog.
- **32-bit Compatibility & Bilingual Support**: `amd64` with `i386` multiarch enabled; Turkish (`tr_TR.UTF-8`, TR-Q) and English (`en_US.UTF-8`, US).

---

## Official APT Repository / Resmi APT Deposu

KaguraLinux ships with `/etc/apt/sources.list.d/kaguralinux.sources` (`kaguralinux-keyring`) pre-configured to pull updates from:

- **URL**: `https://hazeyn0644.github.io/kaguralinux-apt`
- **Suite**: `osakitasann` | **Component**: `main`

Users can update both Debian packages and KaguraLinux apps via **Synaptic** or:

```bash
sudo apt-get update && sudo apt-get full-upgrade
```

---

## Building from Source (macOS / Linux)

Requires **Docker** or **OrbStack** (`brew install --cask orbstack` on macOS).

1. **Build `.deb` packages & signed static APT repository**:
   ```bash
   ./build/publish-apt.sh
   ```
2. **Build the hybrid Live ISO**:
   ```bash
   ./build/build-iso.sh
   ```
3. **Test in UTM / QEMU**: Boot `out/kaguralinux-trixie-amd64.iso` in Legacy BIOS or UEFI mode.

---

## Credits

- **Creator & Lead Developer**: Hamza Baybars Boyraz (`Hazeyn0644`)
- **Repository**: <https://github.com/Hazeyn0644/KaguraLinux>
- **License**: GNU General Public License v3.0 ([LICENSE](LICENSE))
