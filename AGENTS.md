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
- **App Naming Convention (`Kagu*` / `KagU*`)**: User-facing native tools use `Kagu*` branding (single `U` when blending with `U`-initial words): **KaguStore** (`kagura-store`), **KaguCenter**, **KaguReg** & **KaguExit** (`kagura-control`), **KaguMon** (`kagura-monitor`), **KaguWine** (`kagura-wine`), **KaguGuard** (`kagura-guard`, optional in KaguStore), **KaguLogon** (`kagura-greeter`), **KagUpdater** (`kagura-updater`), **KaguWelcome** (`kagura-welcome`), **KaguAbout** (`kagura-about`), **KaguMines** & **KaguPaint** (`kagura-classic-apps`), **KaguSearch** (and planned `KaguWalls`, `KagUSB`, `KaguRadio`), while keeping Debian package names `kagura-*` and `/usr/bin/kagura-*` paths unchanged for APT upgrade compatibility.
- **Build Environment**: Reproducible containerized Debian `live-build` workflow (macOS host via OrbStack/Docker + UTM verification).

## Release & Versioning Policy (2-Layer Decoupled Model)
- **Layer 1 — OS & ISO Version (`MAJOR.MINOR[.PATCH]`)**: Tracked solely by `kaguralinux-base` (`os-release`, `lsb-release`, `motd`), Calamares `branding.desc`, GitHub Releases, and DistroWatch (`./build/bump-os-version.sh`).
  - `X.0`: Major desktop/architecture leap (e.g. `2.0` Dual-Era `KaguY2K` + `KaguAero`).
  - `X.Y`: Feature/visual milestone with fresh ISO (e.g. `1.3` visual refresh & Wallpaper Gallery).
  - `X.Y.Z`: Critical ISO/installer hotfix only.
- **Layer 2 — App Packages (`kagura-*`)**: Independent SemVer per package. Bump and publish to `kaguralinux-apt` only when that specific package changes (never bulk-bump unchanged packages on minor OS releases).
- **Draft-Before-Public ISO Gate**: New Full ISO and NetInstall CI builds always start as owner-only GitHub `Draft` releases and become public (`--draft=false`) only after explicit owner approval.
