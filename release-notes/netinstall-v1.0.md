## KaguraLinux NetInstall Edition v1.0 (Osakitasann) — CD-R Ağ Kurulum Kalıbı

**Geliştirici / Developer:** Hamza Baybars Boyraz (`Hazeyn0644`)  
**Hedef Ortam / Target Media:** ~550–650 MB (CD-R & Eski BIOS / UEFI USB uyumlu)

---

### Türkçe — NetInstall Nedir?
KaguraLinux **NetInstall Edition**, sabit bir büyük canlı sistem yerine doğrudan Debian 13 (`trixie`) + resmi **KaguraLinux APT** depolarından her zaman en güncel sürümü kuran 2 aşamalı hafif bir kurulum kalıbıdır:

1. **1. Aşama — Klasik Windows 95 Mavi Ekran Kurulum (`kagura-netsetup-tui`):**
   - Dil (Türkçe / English) ve klavye (`TR-Q` / `US`) seçimi.
   - Otomatik internet denetimi ve dahili **`nmtui` Wi-Fi / Ethernet** bağlantı sihirbazı (`firmware-iwlwifi`, `firmware-realtek` dahil).
2. **2. Aşama — Minimal Grafik Kurucu (Openbox + Chicago95 Calamares):**
   - GitHub Pages üzerindeki canlı **`groups.yaml`** kataloğunu okur (çevrimdışıysa ISO içi yedeği kullanır):
   - **3 Donanım Profili:**
     - `Performans (Lite)` — Core 2 Duo / 2 GB RAM için ultra hafif Xfce
     - `Standart (Önerilen)` — Sesler, Winamp Audacious, Kagura Store, KaguraMines/Paint
     - `Modern` — 4+ GB RAM için gölge efektleri, LibreOffice, VLC, GIMP ve Flatpak
   - **7 İsteğe Bağlı Bileşen Grubu:** Ofis (LibreOffice veya Core 2 Duo için *AbiWord + Gnumeric*), Retro Oyun & Wine (`i386` hazır), Medya & Grafik, **Geliştirici Araçları** (Linux dersleri ve yazılım geliştirme için `gcc/g++`, `git`, `python3-venv`, `geany`), Flatpak + Flathub, Yazıcı/Tarayıcı ve Klasik Oyunlar.

### English — What is NetInstall Edition?
KaguraLinux **NetInstall Edition v1.0** is a compact (~550–650 MB CD-R sized) hybrid Legacy BIOS + UEFI network installer featuring a 2-stage Windows 95-inspired setup flow:

1. **Stage 1 (`#000080` Blue-Screen TUI):** Bilingual TR/EN language & keyboard selection, automatic connectivity test, and built-in `nmtui` Wi-Fi configuration.
2. **Stage 2 (Minimal Xorg + Openbox + Calamares `netinstall`):** Fetches the live component matrix (`groups.yaml`) with **3 hardware profiles** (`Lite`, `Standard`, `Modern`) and **7 optional component groups** (Office, Retro Gaming/Wine, Media, Developer Tools, Flatpak, Printing, Classic Apps), installing the newest Debian `trixie` + KaguraLinux APT packages directly to disk.

---

### Doğrulama / Checksum
```bash
sha256sum -c kaguralinux-netinstall-amd64.iso.sha256
```
