# KaguraLinux Topluluk Duyuru & Büyüme Kiti (2 Aşamalı Strateji)

Bu dosya, **KaguraLinux** dağıtımını Linux ve retro masaüstü camiasına duyurmak için hazırlanmış hazır metin şablonlarını içerir.

---

## Dalga 1 — Yumuşak Açılış (`v1.0.3` / `v1.1.0` İlk Test Kullanıcıları)

### 1. Instagram (`@kaguralinux`) — İlk 5 Paylaşım / Reels Planı

#### Reels 1 — Tanıtım ("Core 2 Duo'ya Can Veren 90'lar Linux'u")
- **Görsel Akış (15–20 sn):**
  1. (0–4 sn) Klasik bulutlu Plymouth açılış ekranı + alttaki kayan Win95 boot çubuğu.
  2. (4–9 sn) Sağ üst logolu bulut masaüstü + `kagura-sounds` açılış melodisi.
  3. (9–15 sn) Terminalde `fastfetch` (<450 MB RAM, Debian 13 Trixie) + `Sistem Özellikleri` penceresi.
  4. (15–20 sn) "Ücretsiz & Açık Kaynak — Link Bio'da!" ekranı.
- **Açıklama:**
  > 90'lar Windows & Y2K ruhunu modern Debian 13 (Trixie) ile birleştirdim! 💾✨
  > Core 2 Duo'lu eski bilgisayarlardan yeni nesil laptoplara kadar akıcı çalışan **KaguraLinux (Osakitasann)** yayında.
  > • Boşta <450 MB RAM (zram + earlyoom)
  > • Legacy BIOS + UEFI Hibrit ISO
  > • Tam Türkçe & İngilizce
  > 🔗 İndirme ve GitHub linki biyografide! (Live giriş: `kagura` / `live`)
  > `#linux #kaguralinux #debian #windows95 #y2k #retrocomputing #opensource #yazilim #turkcelinux`

#### Gönderi 2 — 4 Resmi Bulut Duvar Kağıdı Vitrini (Carousel)
- 4 slayt: `kagura-clouds-default.jpg`, `kagura-clouds-center.jpg`, `kagura-clouds-large.jpg`, `kagura-clouds-bottom-right.jpg` + 5. slayt: `kagura-control` duvar kağıdı değiştirici ekranı.

#### Reels 3 — "Format Atmadan Tek Komutla Güncelleme (`1.0.0 → 1.1.0`)"
- Terminal veya `kagura-updater` üzerinden `apt full-upgrade` sonrası `kagura-control`, yeni sesler ve bulut duvar kağıdına geçişi gösterin.

#### Gönderi 4 — Hikaye ("Neden KaguraLinux?")
- *Azumanga Daioh* ilhamı, Web 1.0 estetiği ve eski donanımları e-atık olmaktan kurtarma vizyonu.

#### Reels 5 — "Kendi Yazdığımız Win95/2000 Araçları (`v1.1.0`)"
- `kagura-about` + `kagura-control` + `kagura-updater` + klasik Winamp görünümünde Audacious!

---

### 2. Technopat Sosyal (GNU/Linux Bölümü) & `r/LinuxTurkey` Konu Taslağı

**Başlık:**
```text
[Proje / Dağıtım] KaguraLinux v1.1.0 (Osakitasann) — 90'lar Windows & Y2K Estetikli, Core 2 Duo Dostu Debian 13 Dağıtımı
```

**İçerik:**
```markdown
Merhaba arkadaşlar,

Kendi geliştirdiğim ve **Azumanga Daioh**'daki Kagura karakterinden ilham alan açık kaynaklı (GPL-3.0-or-later) Linux dağıtımım **KaguraLinux**'u (kod adı: *Osakitasann*) sizlerle paylaşmak ve gerçek donanım testlerinizi/geri bildirimlerinizi almak istiyorum.

### Neden Böyle Bir Dağıtım?
Günümüzde birçok dağıtım ya çok ağırlaşıyor ya da eski/modern görünüm arasında tutarsız kalıyor. KaguraLinux'un iki temel amacı var:
1. **Gerçekten Eski Donanımda Akıcı Çalışmak:** Intel Core 2 Duo (`x86_64-v1`), 2–4 GB RAM ve Legacy BIOS makinelerden modern UEFI/NVMe sistemlere kadar kutudan çıktığı gibi performanslı çalışmak (OpenGL compositing varsayılan kapalı, `zram-tools` `zstd` + `earlyoom` aktif, boşta ~450 MB altı RAM, `i386` 32-bit multiarch hazır).
2. **90'lar Windows 95/2000 & Y2K / Web 1.0 Ruhu:** Yalnızca Xfce teması giydirilmiş bir imaj değil; kendi yazdığımız hafif GTK3 sistem araçlarıyla bütünleşik bir deneyim sunuyor:
   - `kagura-welcome`: Live modda TR/EN dil ve TR-Q klavye seçicisi + parolasız Calamares başlatıcı; kurulum sonrası rehber.
   - `kagura-about`: Windows 2000 tarzı *Sistem Özellikleri* ve donanım özeti penceresi.
   - `kagura-updater`: Windows 2000 tarzı tek tıkla grafik güncelleme yöneticisi.
   - `kagura-control`: Windows 95/98 tarzı Denetim Masası (4 resmi bulut duvar kağıdı, sistem sesleri, klavye, `zram`/compositor).
   - `kagura-sounds`: Matematiksel olarak sentezlenmiş 90'lar açılış/bildirim sesleri.
   - Klasik Winamp arayüzlü **Audacious** + Y2K tarzı **Firefox ESR** ve çevrimdışı Web 1.0 başlangıç sayfası.

### İndirme ve Test Bilgileri
- **Web Sitesi:** https://hazeyn0644.github.io/KaguraLinux/
- **GitHub & ISO (SHA256 ile):** https://github.com/Hazeyn0644/KaguraLinux/releases/latest
- **Resmi GPG İmzalı APT Deposu:** `https://hazeyn0644.github.io/kaguralinux-apt/`
- **Canlı Oturum (Live) Girişi:** Kullanıcı: `kagura` | Şifre: `live`
- **Topluluk / Reddit:** https://www.reddit.com/r/KaguraLinux/

Eski dizüstü veya masaüstü cihazlarınızda Live USB ya da sanal makinede deneyip sonuçları, hataları ve fikirlerinizi paylaşırsanız çok sevinirim!
```

---

### 3. `r/unixporn` Gönderi Taslağı

**Title:**
```text
[Xfce / KaguraLinux] I built a Debian 13 (Trixie) distro with 1990s Windows & Y2K aesthetics + custom GTK3 tools
```

**Comment (Details):**
```markdown
- **Distro:** KaguraLinux 1.1.0 (Osakitasann) — Debian 13 (Trixie) base, `amd64` + `i386` multiarch
- **DE / WM:** Xfce 4.20 + Xfwm4 (compositing disabled for <450 MB idle RAM)
- **Theme & Icons:** Chicago95 + custom 神楽 KaguraLinux pixel badge
- **Custom Tools Written in Python3/GTK3:**
  - `kagura-about` (Win2000 System Properties)
  - `kagura-control` (Win95/98 Control Panel)
  - `kagura-updater` (Win2000 Update Manager)
  - `kagura-welcome` (Dual-mode Live/Installed wizard)
  - `kagura-sounds` (Procedurally synthesized 90s chimes)
- **Boot:** Custom Windows 95/98-style Clouds Plymouth splash with scrolling animated boot bar
- **Source & ISO:** https://github.com/Hazeyn0644/KaguraLinux
```

---

## Dalga 2 — Global Çıkış (`v1.1.0` ISO & Ekran Görüntüleri Hazır Olduğunda)

### 4. DistroWatch Resmi Başvuru E-Postası (`distro@distrowatch.com` / `submit`)
*(Göndermeden önce `https://distrowatch.com/dwres.php?resource=submit` sayfasındaki güncel alıcı adresini kontrol edin.)*

**Subject:**
```text
New Distribution Submission: KaguraLinux (Debian 13 Trixie-based, Lightweight 90s Windows & Y2K Aesthetic)
```

**Body:**
```text
Hello DistroWatch Team,

I would like to submit my Linux distribution, KaguraLinux, for inclusion on DistroWatch. Below are the project details according to your submission guidelines:

- Distribution Name: KaguraLinux (Current Release: 1.1.0 "Osakitasann")
- Origin: Turkey (Bilingual English & Turkish out of the box)
- Base: Debian 13 (Trixie) — amd64 with i386 multiarch pre-enabled
- Desktop Environment: Xfce + Chicago95
- Architecture: x86_64 (BIOS Legacy ISOLINUX + UEFI amd64/ia32 GRUB2 hybrid ISO)
- Official Website: https://hazeyn0644.github.io/KaguraLinux/
- Source Code & Issue Tracker: https://github.com/Hazeyn0644/KaguraLinux
- Release History & Direct ISO Downloads (with SHA256): https://github.com/Hazeyn0644/KaguraLinux/releases
- Official GPG-Signed APT Repository: https://hazeyn0644.github.io/kaguralinux-apt/
- Community Forum: https://github.com/Hazeyn0644/KaguraLinux/discussions & https://www.reddit.com/r/KaguraLinux/
- Developer / Maintainer: Hamza Baybars Boyraz (Hazeyn0644)

Short Description:
KaguraLinux is a lightweight, GPL-3.0-or-later open-source desktop Linux distribution inspired by Kagura from Azumanga Daioh. Blending 1990s Windows and Y2K / Web 1.0 aesthetics with low-resource engineering (zram-tools, earlyoom, non-composited Xfce keeping idle RAM under ~450 MB), it supports systems ranging from Intel Core 2 Duo (2 GB RAM, Legacy BIOS) to modern UEFI/NVMe hardware. It ships custom GTK3 desktop utilities (kagura-welcome, kagura-about, kagura-updater, kagura-control, kagura-sounds), Audacious in Classic Winamp skin mode, Y2K-styled Firefox ESR, and a Calamares installer.

Live Session Credentials: Username `kagura`, Password `live`.

Thank you for your time and consideration!

Best regards,
Hamza Baybars Boyraz (Hazeyn0644)
```

---

### 5. `r/linux` / `r/vintagecomputing` / `r/DistroHopping` Tanıtım Taslağı
```text
Title: KaguraLinux 1.1.0 — Keeping Core 2 Duo PCs alive with Debian 13 + genuine 90s Windows/Y2K UI (custom Win95/2000 GTK3 tools, <450 MB RAM)
```
Kısa teknik özet + ISO/GitHub bağlantısı + canlı giriş (`kagura`/`live`) + özellikle *Core 2 Duo / ThinkPad* kullanıcılarından uyumluluk testi daveti.

---

### 6. Linux YouTuber Basın Kiti (E-posta / DM Şablonu)
```text
Merhaba [İsim],

90'lar Windows / Y2K estetiğini Debian 13 (Trixie) tabanlı hafif bir sistemle birleştiren açık kaynaklı KaguraLinux dağıtımımın v1.1.0 sürümünü yayınladım.

Öne çıkan özellikler:
- Eski Core 2 Duo'dan modern donanımlara (<450 MB boşta RAM, BIOS + UEFI hibrit ISO)
- Özgün Python/GTK3 araçlar: Win2000 Sistem Özellikleri, Win2000 Güncelleme Yöneticisi, Win95/98 Denetim Masası ve telifsiz 90'lar açılış sesleri
- Windows 95/98 tarzı kayan boot barlı Plymouth açılış ekranı + Winamp arayüzlü Audacious

İnceleme videosu veya kısa bakış için ilginizi çekerse tüm bağlantılar:
- Web & İndirme: https://hazeyn0644.github.io/KaguraLinux/
- Live Giriş: Kullanıcı `kagura`, Şifre `live`
- GitHub & Sürüm Notları: https://github.com/Hazeyn0644/KaguraLinux

Geri bildirimleriniz benim için çok değerli, sevgiler!
Hamza Baybars Boyraz (Hazeyn0644)
```
