<p align="center">
  <img src="docs/assets/logo.png" width="210" alt="KaguraLinux Logo">
</p>

<h1 align="center">KaguraLinux (Osakitasann)</h1>

<p align="center">
  <b>Debian 13 (Trixie) tabanlı • 90'lar Windows &amp; Y2K estetiği • Core 2 Duo'dan modern donanımlara</b><br>
  Created &amp; maintained by <b>Hamza Baybars Boyraz (<code>Hazeyn0644</code>)</b>
</p>

<p align="center">
  <a href="https://kaguralinux.com.tr/"><img src="https://img.shields.io/badge/Website-kaguralinux.com.tr-008080?style=flat-square" alt="Website"></a>
  <a href="https://github.com/Hazeyn0644/KaguraLinux/releases/latest"><img src="https://img.shields.io/github/v/release/Hazeyn0644/KaguraLinux?style=flat-square&color=174a91" alt="Latest Release"></a>
  <a href="https://hazeyn0644.github.io/kaguralinux-apt/"><img src="https://img.shields.io/badge/APT_Repo-osakitasann-2f77c8?style=flat-square" alt="APT Repo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0--or--later-blue?style=flat-square" alt="GPL-3.0-or-later"></a>
  <a href="https://kreosus.com/kaguralinux?utm_source=kreosus_embed&utm_medium=badge&utm_campaign=kaguralinux"><img src="https://kreosus.com/badge/kaguralinux.svg" alt="Support on Kreosus" height="20"></a>
</p>

---

## Overview / Genel Bakış

**KaguraLinux** is a lightweight desktop Linux distribution inspired by **Kagura** (*Azumanga Daioh*), blending **1990s Windows & Y2K / Web 1.0 aesthetics** with practical low-resource engineering. Built on **Debian 13 (`trixie`)** (`amd64` + `i386` multiarch), it runs smoothly from **Intel Core 2 Duo** machines (2–4 GB RAM, Legacy BIOS) up to modern **UEFI / NVMe / Wi-Fi 6E+** systems.

### Release Channels &amp; Architecture / Yayın Kanalları ve Mimari

| Channel / Item | Current Status |
| --- | --- |
| **Full Desktop ISO** | **`1.3.0` (`osakitasann`)** — current downloadable hybrid Live &amp; Calamares ISO |
| **APT Package Channel** | **`1.3.2` (`kaguralinux-base 1.3.2`)** — in-place upgrade via configured APT repository |
| **1.3.2 Full ISO** | Not yet released (in development / testing) |
| **NetInstall ISO** | Private testing (not a public stable download) |
| **Architecture** | Native `x86_64` (`amd64`) + `i386` multiarch enabled |
| **ARM64 / Apple Silicon** | **Native ARM64 ISO is not supported.** Apple Silicon Macs can test via experimental `x86_64` UTM/QEMU emulation |

- **Low-Resource Design**: `zram-tools` (`zstd`), `earlyoom`, and non-composited Xfce (`use_compositing=false`) target low idle memory usage (typically well below modern desktop environments; no formal cross-hardware benchmark methodology is published yet).
- **Hybrid BIOS & UEFI Boot**: Boots on Legacy BIOS (ISOLINUX) and UEFI (`amd64` / `ia32` GRUB2) with custom KaguraLinux Plymouth & GRUB branding.
- **Authentic Retro Stack**: Xfce + Chicago95, Windows 2000 single bottom taskbar, Audacious (classic Winamp skin mode), Firefox ESR (Y2K `userChrome.css` + offline Web 1.0 start page), lightweight media/PDF tools (`atril`, `mpv`, `galculator`), and Calamares installer.
- **Native KaguraLinux Tools (`.deb`)** — versions reflect `main` (`packages/*/DEBIAN/control`):
  - **KaguTurbo &amp; Base Identity** (`kaguralinux-base` `1.3.2`): System identity, APT branding hooks, and low-latency desktop defaults.
  - **KaguStore** (`kagura-store` `2.1.0`): Curated 90s Explorer-style Software Center with APT, Flatpak/Flathub, and AppImage support.
  - **KagUpdater** (`kagura-updater` `2.1.0`): 1998 Windows Update V2-style system update manager covering kernel, firmware, graphics/Mesa, and security packages from configured APT repositories.
  - **KaguCenter, KaguReg &amp; KaguExit** (`kagura-control` `1.3.4`): KaguCenter 1.3 Control Panel for wallpapers, color schemes, retro sounds, keyboard layout, and `zram`/compositing toggles, plus `KaguReg` (Xfconf viewer/editor) and `KaguExit`.
  - **KaguMon** (`kagura-monitor` `1.3.0`): Classic Win98 hardware performance &amp; stress monitor (`Ctrl+Alt+Del`).
  - **KaguGuard** (`kagura-guard` `1.3.0`, optional in KaguStore): Real-time `inotify` file integrity, permission, and backup shield.
  - **KaguWine** (`kagura-wine` `1.0.0`): One-click Windows `.exe` / `.msi` Wine compatibility wizard (application compatibility varies by software).
  - **KaguLogon** (`kagura-greeter` `1.3.0`): Windows 98-style LightDM greeter &amp; lock screen.
  - **KaguWelcome** (`kagura-welcome` `1.2.3`): Live language selector (TR/EN) + installer launcher in Live mode; onboarding wizard once installed.
  - **KaguAbout** (`kagura-about` `1.2.2`): Windows 2000-style *System Properties* hardware &amp; OS dialog.
  - **KaguMines** &amp; **KaguPaint** (`kagura-classic-apps` `1.2.2`): Pure Python/GTK3 Win95 Minesweeper and raster Paint editor.
  - `kagura-sounds` (`1.2.1`): Royalty-free synthesized 90s startup, shutdown, and alert chimes.
  - `kagura-profile-{lite,standard,modern}` (`1.3.0` / `1.2.1` / `1.2.1`): Hardware-tailored profile metapackages for Core 2 Duo to modern PCs.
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

- **Official Website**: <https://kaguralinux.com.tr/>
- **Download Full Live ISO (`v1.3.0`)**: <https://github.com/Hazeyn0644/KaguraLinux/releases/latest>
- **NetInstall CD ISO**: Currently in **private testing** (not yet offered as a public stable download; follow status on <https://kaguralinux.com.tr/download.html>)
- **Live Session Credentials / Canlı Oturum Girişi**: Username `kagura` / Password `live`
- **Official APT Archive (`1.3.2` channel)**: <https://hazeyn0644.github.io/kaguralinux-apt/> (`osakitasann/main`, GPG-signed)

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

### Founding Supporters / Kurucu Destekçiler

- **[Netiwahu](https://github.com/netIwahu)** (`@netIwahu`) — **Founding Supporter / Kurucu Destekçi**

> We sincerely thank Netiwahu for believing in KaguraLinux and supporting its development. Netiwahu is one of our Founding Supporters.
>
> KaguraLinux'a duyduğu güven ve verdiği değerli destek için Netiwahu'ya teşekkür ederiz. Kendisi, projemizin Kurucu Destekçilerinden biridir.

---

## Building from Source (macOS / Linux)

Requires **Docker** or **OrbStack** (`brew install --cask orbstack` on macOS).

```bash
./build/build-debs.sh           # Build .deb packages into out/debs/
./build/build-iso.sh            # Build Full hybrid Live & Calamares ISO + .sha256 in out/
./build/build-netinstall-iso.sh # Build NetInstall ISO (private testing) in out/
./build/publish-apt.sh          # Maintainer-only: build GPG-signed APT repo into apt-repo/
```

> Note: `./build/publish-apt.sh` requires the maintainer's private signing key at `.secrets/kaguralinux-signing-key.asc` (never commit GPG keys). All Debian Trixie build tools are installed automatically inside `build/Dockerfile.builder`.

---

## Credits

- **Creator & Lead Developer**: Hamza Baybars Boyraz (`Hazeyn0644`)
- **License**: GNU General Public License v3.0 or later ([LICENSE](LICENSE)); third-party components retain their own licenses. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [ASSET_PROVENANCE.md](ASSET_PROVENANCE.md).
