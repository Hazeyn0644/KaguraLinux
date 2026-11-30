<p align="center">
  <img src="docs/assets/logo.png" width="210" alt="KaguraLinux Logo">
</p>

<h1 align="center">KaguraLinux 1.3.0 (Osakitasann)</h1>

<p align="center">
  <b>Debian 13 (Trixie) tabanlı • 90'lar Windows &amp; Y2K estetiği • Core 2 Duo'dan modern donanımlara</b><br>
  Created &amp; maintained by <b>Hamza Baybars Boyraz (<code>Hazeyn0644</code>)</b>
</p>

<p align="center">
  <a href="https://hazeyn0644.github.io/KaguraLinux/"><img src="https://img.shields.io/badge/Website-hazeyn0644.github.io-008080?style=flat-square" alt="Website"></a>
  <a href="https://github.com/Hazeyn0644/KaguraLinux/releases/latest"><img src="https://img.shields.io/github/v/release/Hazeyn0644/KaguraLinux?style=flat-square&color=174a91" alt="Latest Release"></a>
  <a href="https://hazeyn0644.github.io/kaguralinux-apt/"><img src="https://img.shields.io/badge/APT_Repo-osakitasann-2f77c8?style=flat-square" alt="APT Repo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-blue?style=flat-square" alt="GPL-3.0"></a>
  <a href="https://kreosus.com/kaguralinux?utm_source=kreosus_embed&utm_medium=badge&utm_campaign=kaguralinux"><img src="https://kreosus.com/badge/kaguralinux.svg" alt="Support on Kreosus" height="20"></a>
</p>

---

## Overview / Genel Bakış

**KaguraLinux** is a lightweight desktop Linux distribution inspired by **Kagura** (*Azumanga Daioh*), blending **1990s Windows & Y2K / Web 1.0 aesthetics** with practical low-resource engineering. Built on **Debian 13 (`trixie`)** (`amd64` + `i386` multiarch), it runs smoothly from **Intel Core 2 Duo** machines (2–4 GB RAM, Legacy BIOS) up to modern **UEFI / NVMe / Wi-Fi 6E+** systems.

- **Low RAM Footprint**: `zram-tools` (`zstd`), `earlyoom`, and non-composited Xfce (`use_compositing=false`) keep idle memory under ~450 MB.
- **Hybrid BIOS & UEFI Boot**: Boots on Legacy BIOS (ISOLINUX) and UEFI (`amd64` / `ia32` GRUB2) with custom KaguraLinux Plymouth & GRUB branding.
- **Authentic Retro Stack**: Xfce + Chicago95, Windows 2000 single bottom taskbar, Audacious (classic Winamp skin mode), Firefox ESR (Y2K `userChrome.css` + offline Web 1.0 start page), lightweight media/PDF tools (`atril`, `mpv`, `galculator`), and Calamares installer.
- **Native KaguraLinux Tools (`.deb`)**:
  - **KaguWelcome** (`kagura-welcome`): Live language selector (TR/EN) + installer launcher in Live mode; onboarding, Synaptic, and community wizard once installed.
  - **KaguAbout** (`kagura-about`): Windows 2000-style *System Properties* hardware & OS dialog.
  - **KagUpdater** (`kagura-updater`): Windows 2000-style graphical Update Manager + zero-overhead one-shot login update checker.
  - **KaguCenter** (`kagura-control`): Windows 95/98-style Control Panel for wallpapers, retro sounds, keyboard layout, and `zram`/compositing performance toggles.
  - **KaguStore** (`kagura-store`): Curated 90s Explorer-style Software Center with one-click APT, Flatpak/Flathub, and AppImage support.
  - **KaguMines** & **KaguPaint** (`kagura-classic-apps`): Pure Python/GTK3 Win95 Minesweeper and raster Paint editor.
  - `kagura-sounds`: Royalty-free synthesized 90s startup, shutdown, and alert chimes.
  - `kagura-profile-{lite,standard,modern}`: Hardware-tailored profile metapackages for Core 2 Duo to modern PCs.
- **Bilingual**: Full Turkish (`tr_TR.UTF-8`, TR-Q) and English (`en_US.UTF-8`, US) support.

---

## Screenshots / Ekran Görüntüleri

| Desktop & Start Menu / Masaüstü & Başlat Menüsü | KaguCenter & KagUpdater / Denetim Masası & Güncelleme |
| :---: | :---: |
| <img src="docs/assets/screenshots/desktop-start.jpg" alt="Desktop and Start Menu" width="420"> | <img src="docs/assets/screenshots/control-updater.jpg" alt="KaguCenter and KagUpdater" width="420"> |
| **Firefox ESR & KaguSearch (Web 1.0)** | **KaguAbout — System Properties / Sistem Özellikleri** |
| <img src="docs/assets/screenshots/kagusearch.png" alt="Firefox ESR and KaguSearch" width="420"> | <img src="docs/assets/screenshots/system-properties.jpg" alt="System Properties dialog" width="420"> |

---

## Download & Official APT Repository

- **Official Website**: <https://hazeyn0644.github.io/KaguraLinux/>
- **Download Full Live ISO (`v1.3.0`)**: <https://github.com/Hazeyn0644/KaguraLinux/releases/latest>
- **Download NetInstall CD ISO (`netinstall-v1.0`, ~600 MB)**: <https://github.com/Hazeyn0644/KaguraLinux/releases/tag/netinstall-v1.0>
- **Live Session Credentials / Canlı Oturum Girişi**: Username `kagura` / Password `live`
- **Official APT Archive**: <https://hazeyn0644.github.io/kaguralinux-apt/> (`osakitasann/main`, GPG-signed)

```bash
sudo apt-get update && sudo apt-get full-upgrade
```

---

## Community & Support / Topluluk ve Destek

- **Q&A, Ideas & Hardware Showcase**: [GitHub Discussions](https://github.com/Hazeyn0644/KaguraLinux/discussions)
- **Bug Reports & Feature Requests**: [Issue Templates](https://github.com/Hazeyn0644/KaguraLinux/issues/new/choose)
- **Reddit Community**: [r/KaguraLinux](https://www.reddit.com/r/KaguraLinux/)
- **Instagram**: [@kaguralinux](https://www.instagram.com/kaguralinux/)
- **Support Development (Kreosus)**: [kreosus.com/kaguralinux](https://kreosus.com/kaguralinux)

---

## Building from Source (macOS / Linux)

Requires **Docker** or **OrbStack** (`brew install --cask orbstack` on macOS).

```bash
./build/publish-apt.sh          # Build .deb packages & GPG-signed APT repository
./build/build-iso.sh            # Build Full hybrid Live & Calamares ISO in out/
./build/build-netinstall-iso.sh # Build ~600 MB CD-R NetInstall ISO in out/
```

---

## Credits

- **Creator & Lead Developer**: Hamza Baybars Boyraz (`Hazeyn0644`)
- **License**: GNU General Public License v3.0 ([LICENSE](LICENSE))
