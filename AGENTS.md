# KaguraLinux Project Rules

## Identity & Attribution
- **Distribution Name**: `KaguraLinux` (inspired by Kagura from *Azumanga Daioh*).
- **Creator & Lead Developer**: **Hamza Baybars Boyraz** (`Hazeyn0644`). Preserve this attribution in system identity files (`/etc/os-release`, MOTD, installer branding, and About dialogs).

## Technical & Compatibility Invariants
- **Base**: Debian (`trixie`, `amd64` with `i386` multiarch enabled).
- **Hardware Range**: Must support Intel Core 2 Duo (`x86_64-v1`, 2–4 GB RAM, Legacy BIOS) up to modern UEFI/NVMe/Wi-Fi 6E+ systems.
- **Boot**: Hybrid ISO supporting both Legacy BIOS (ISOLINUX) and UEFI (GRUB2).
- **Low-Resource Defaults**: Keep idle RAM under ~450 MB. Use `zram-tools` (`zstd`/`lz4`), `earlyoom`, and keep heavy OpenGL window compositing disabled by default (`xfwm4` `use_compositing=false`).
- **Localization**: Bilingual support for Turkish (`tr_TR.UTF-8`, TR-Q) and English (`en_US.UTF-8`, US).

## Aesthetic & Software Constraints
- **Visual Direction**: 1990s Windows + Y2K / Skeuomorphism / Web 1.0 aesthetic.
- **Desktop Stack**: Xfce + Chicago95 base, Audacious (classic Winamp skin), Firefox ESR (classic/Y2K `userChrome.css` + Web 1.0 welcome page), and Calamares themed as a 90s Setup Wizard.
- **Build Environment**: Reproducible containerized Debian `live-build` workflow (macOS host via OrbStack/Docker + UTM verification).
