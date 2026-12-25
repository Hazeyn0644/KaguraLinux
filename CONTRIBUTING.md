# Contributing to KaguraLinux

Thank you for your interest in contributing to **KaguraLinux** — a lightweight, Debian 13 (`trixie`) based desktop distribution (`amd64` + `i386` multiarch) designed for systems ranging from Intel Core 2 Duo (`x86_64-v1`, Legacy BIOS) to modern UEFI hardware, with a 1990s Windows & Y2K aesthetic.

## Contribution Model

KaguraLinux follows a **Community Contributor** model, with participation levels and Core Team responsibilities defined in [GOVERNANCE.md](GOVERNANCE.md):

1. **Fork** this repository to your own GitHub account.
2. Create a focused **feature/fix/docs branch** from `main`.
3. Sign off your commits under **DCO 1.1** (`git commit -s`; see below).
4. Open a **Pull Request (PR)** targeting `main`.

> **Governance note:** Project creator and lead developer **Hamza Baybars Boyraz (`Hazeyn0644`)** retains final approval authority over architecture, roadmap, security policy, PR merges, and releases. Submitting contributions does not automatically grant maintainer or admin permissions. See [GOVERNANCE.md](GOVERNANCE.md) for details.

## Areas Open for Contribution

- **Bug reports & hardware testing** (especially real Legacy BIOS / Core 2 Duo, UEFI, VM, and peripheral reports).
- **Documentation & website improvements** (`README.md`, `docs/`, TR/EN parity).
- **Focused bug fixes** in existing `kagura-*` tools or shell hooks.
- **Turkish / English translation fixes** and terminology consistency.
- **CI, build-script, and packaging reliability improvements**.

For large features or architectural changes, please open a [GitHub Discussion](https://github.com/Hazeyn0644/KaguraLinux/discussions) or Issue before investing significant time.

## Branch Naming & Commit Messages

Use short, descriptive branch names:

- `docs/<short-topic>` — documentation and website edits
- `fix/<short-topic>` — bug fixes
- `ci/<short-topic>` — workflow and maintenance updates
- `feat/<short-topic>` — new features (after alignment with project direction)

Follow concise conventional commit prefixes where helpful (e.g., `docs: ...`, `fix: ...`, `ci: ...`, `refactor: ...`). Keep each PR small, focused, and easy to review.

## Code, Documentation & Licensing Standards

- **Low-resource defaults:** Preserve support for `x86_64-v1` (Core 2 Duo) and avoid introducing heavy background services or default window compositing (`use_compositing=false`).
- **Naming convention:** User-facing native tools use `Kagu*` branding while Debian package names (`kagura-*`) and `/usr/bin/kagura-*` paths remain unchanged for APT upgrade compatibility.
- **Bilingual UI & docs:** Maintain meaning parity between Turkish (`tr_TR.UTF-8` / `data-tr`) and English (`en_US.UTF-8` / `data-en`) wherever both languages are present.
- **Version policy:** Do not bump OS versions or Debian package versions unless the PR specifically requires and documents a release change.
- **Licensing:** Original KaguraLinux software code is governed by the license specified in [LICENSE](LICENSE) and any applicable file-level copyright/license notices. (Any planned license update is tracked separately and is not assumed to be active on `main` until adopted.) Original maintainer-authored documentation prose explicitly listed in [DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md) is licensed under **CC BY 4.0** (<https://creativecommons.org/licenses/by/4.0/>); **CC BY 4.0 does not apply to source code, scripts, or code samples**. Do not submit third-party assets, fonts, icons, sounds, or code without clear license compatibility and attribution.
- **Documentation contributions (EN):** New documentation contributors must: (1) identify the relevant file's license (see [DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md)), (2) preserve required attribution, (3) verify that they have the right to submit the material, and (4) declare third-party sources and licenses.
- **Dokümantasyon katkıları (TR):** Yeni dokümantasyon katkıcıları: (1) ilgili dosyanın lisansını belirlemeli ([DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md)), (2) gerekli atıfları korumalı, (3) materyali gönderme hakkına sahip olduklarını doğrulamalı ve (4) üçüncü taraf kaynakları ile lisanslarını açıkça bildirmelidir. Yalnızca [DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md) içinde açıkça listelenen özgün bakımcı dokümantasyon düzyazısı **CC BY 4.0** altındadır. Listelenmeyen veya karma yazarlı belgeler kendi geçerli lisanslarına tabi olmaya devam eder. Kaynak kodu, betikler ve kod örnekleri ilgili yazılım lisansı altında kalır (asla CC BY 4.0 değildir).

## Testing Expectations

Before opening a PR, run the checks relevant to your changes:

- **Shell scripts / hooks:** `bash -n <file>` / `sh -n <file>`
- **Python files:** `python3 -m py_compile <file>`
- **Packaging:** `.deb` build check (`dpkg-deb --build`) or ensure GitHub Actions `KaguraLinux CI` passes
- **Whitespace / diffs:** `git diff --check`
- **Docs / YAML:** verify links, TR/EN parity, and valid YAML syntax when editing templates or workflows

If a test could not be run in your environment (e.g., physical hardware, USB flashing, live ISO boot, or Node.js unavailable), **explicitly state that in the PR description** rather than claiming it passed.

## Security-Sensitive Changes & Secrets

- **Never commit private GPG keys**, API tokens, passwords, or `.secrets/` contents.
- **Do not post exploit code, credentials, or sensitive security details** in public Issues or PRs.
- Flag changes that touch authentication, polkit, `pkexec`, file permissions, symlinks, downloads, or APT signing clearly under **Security Considerations** in your PR.

---

## Developer Certificate of Origin (DCO 1.1) & CLA Policy

### English

KaguraLinux uses the **Developer Certificate of Origin Version 1.1** (verbatim text in [DCO](DCO)) for future contributions.

- **What DCO is and why we use it:** The DCO is a lightweight statement certifying that you created your contribution (or otherwise have the right to submit it) under the applicable open-source license indicated in the file. It keeps contribution provenance clear without requiring heavy legal paperwork.
- **How to sign off commits:** Use `git commit -s` to automatically append a `Signed-off-by` trailer using your Git identity:
  ```bash
  git commit -s -m "fix: describe your change"
  ```
  When appropriate (for example, when amending or manually editing a commit message), you can add the line manually:
  ```text
  Signed-off-by: Your Name <your.email@example.com>
  ```
- **DCO sign-off vs. GPG/SSH commit signature:** A `Signed-off-by` line is a legal/origin attestation inside the commit message. It is **not** a cryptographic signature. A GPG or SSH signature (`git commit -S`) cryptographically verifies who produced the commit; the two serve different purposes and may be used together.
- **Your rights and third-party material:** By adding `Signed-off-by`, you certify that you have the right to submit the code, documentation, or assets. Any third-party material must carry a compatible license and proper attribution.
- **Third-party media contributions (images, audio, fonts, themes, icons):** Contributors must identify the source and license, preserve required attributions, and verify license compatibility. Media assets with unclear origin or redistribution permission will **not** be accepted until verified. A DCO sign-off alone does **not** supply or cure a missing media license.
- **Privacy notice (public Git history):** `Signed-off-by` lines are stored in the public Git commit history. Under DCO 1.1 section (d), personal information submitted with a contribution is maintained indefinitely in the public record. Contributors who prefer not to publish a personal email address may use their GitHub noreply email address, configured to match the noreply address associated with their GitHub account. Note that a GitHub noreply address can hide your personal email address, but the display name in the commit/sign-off may still be publicly visible and the noreply address remains associated with your GitHub account. See GitHub's guide on [setting your commit email address](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address).
- **No copyright transfer & not a CLA:** **DCO does not transfer copyright ownership to KaguraLinux** and does **not** authorize relicensing beyond the license indicated for each file. Contributions remain subject to the applicable license indicated for their respective files (see [LICENSE](LICENSE) and [DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md)). **DCO is not a CLA** and does not independently grant additional relicensing rights.
- **Effective date (prospective only):** Effective when this governance PR is merged into `main`. Commit IDs already present before that moment remain exempt (do **not** rewrite Git history), are **not** relicensed, and their copyright ownership is unchanged. New commit IDs first submitted after that moment require DCO sign-off, **even when added to an older open pull request**. Editable Git author dates are **not** used as the sole evidence of whether a commit is exempt. Adopting DCO does **not** resolve any separate historical `GPL-3.0` vs. `GPL-3.0-or-later` licensing question.
- **No CLA:** KaguraLinux does **not** require a Contributor License Agreement (CLA) and uses a DCO-based inbound contribution model. Any future CLA, dual licensing, or broader relicensing requires a separate project decision and transparent contributor consent.
- **Current enforcement:** DCO sign-off is currently a documented contribution expectation (no mandatory DCO bot or branch-protection gate is installed in this initial iteration).

### Türkçe

KaguraLinux, bundan sonraki katkılar için **Developer Certificate of Origin Version 1.1 (DCO 1.1)** beyanını benimser (değiştirilmemiş resmî metin: [DCO](DCO)).

- **DCO nedir ve neden kullanılır?** DCO, katkıyı kendinizin oluşturduğunu veya dosyada belirtilen açık kaynak lisansı altında gönderme hakkına sahip olduğunuzu doğrulayan hafif bir geliştirici beyanıdır. Ağır hukuki süreçlere girmeden katkı kökenini şeffaf tutar.
- **Commit nasıl imzalanır (`sign-off`)?** Git kimliğinizle otomatik olarak `Signed-off-by` satırı eklemek için `git commit -s` kullanın:
  ```bash
  git commit -s -m "fix: değişikliği özetleyin"
  ```
  Gerektiğinde (ör. bir commit mesajını düzenlerken) bu satırı elle de ekleyebilirsiniz:
  ```text
  Signed-off-by: Adınız Soyadınız <eposta@ornek.com>
  ```
- **DCO sign-off ile GPG/SSH commit imzası farkı:** `Signed-off-by` satırı, commit mesajına eklenen bir köken/hak beyanıdır; **kriptografik bir imza değildir**. GPG veya SSH imzası (`git commit -S`) ise commit'i kimin oluşturduğunu kriptografik olarak doğrular. İkisi farklı amaçlara hizmet eder ve birlikte kullanılabilir.
- **Hak doğrulama ve üçüncü taraf materyaller:** `Signed-off-by` ekleyen katkıcı, gönderdiği kod, dokümantasyon veya varlıkları sunma hakkına sahip olduğunu doğrulamakla yükümlüdür. Üçüncü taraf materyaller uyumlu lisansa ve doğru atfa sahip olmalıdır.
- **Üçüncü taraf medya katkıları (görsel, ses, font, tema, ikon):** Katkıcı kaynağı ve lisansı belirtmeli, gerekli atıfları korumalı ve lisans uyumluluğunu doğrulamalıdır. Kaynağı veya dağıtım izni belirsiz medya varlıkları, doğrulama yapılana kadar **kabul edilmez**. DCO imzası tek başına eksik bir medya lisansını tamamlamaz.
- **Gizlilik bildirimi (herkese açık Git geçmişi):** `Signed-off-by` bilgileri herkese açık Git commit geçmişinde tutulur. DCO 1.1 (d) maddesi, katkıyla birlikte sunulan kişisel bilgilerin kamuya açık kayıtta süresiz tutulacağını belirtir. Kişisel e-posta adresini paylaşmak istemeyen katkıcılar, GitHub hesaplarıyla ilişkilendirilen doğru **GitHub noreply** e-posta adresini kendi Git yapılandırmasında kullanabilir. GitHub noreply adresi kişisel e-posta adresini gizleyebilir; ancak commit/sign-off içindeki görünen ad yine herkese açık olabilir ve noreply adresi GitHub hesabıyla ilişkilendirilebilir. Ayrıntılar için GitHub'ın resmî [commit e-posta adresi ayarlama rehberine](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address) bakabilirsiniz.
- **Telif devri yoktur & CLA değildir:** **DCO, telif hakkı sahipliğini KaguraLinux'a devretmez** ve her dosya için belirtilen lisansın ötesinde yeniden lisanslama yetkisi vermez. Katkılar ilgili dosyalarda belirtilen geçerli lisans altında kalır ([LICENSE](LICENSE) ve [DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md)). **DCO bir CLA değildir** ve tek başına ek yeniden lisanslama hakkı vermez.
- **Yürürlük tarihi (yalnızca ileriye dönük):** Bu politika, governance PR'ının `main` dalına birleştirildiği anda yürürlüğe girer. Bu andan **önce** zaten mevcut olan commit ID'leri muaf kalır (Git geçmişi yeniden yazılmaz), yeniden lisanslanmaz ve telif sahiplikleri değişmez. Bu andan **sonra** ilk kez gönderilen yeni commit ID'leri, daha önce açılmış eski bir PR'a eklenmiş olsalar bile DCO `Signed-off-by` satırı gerektirir. Değiştirilebilir Git yazar tarihleri (*author date*), bir commit'in muaf olup olmadığının **tek kanıtı** olarak kullanılmaz. DCO'nun benimsenmesi, ayrı lisans denetiminde belirlenen tarihsel `GPL-3.0` vs `GPL-3.0-or-later` konusunu tek başına çözmez.
- **CLA politikası:** KaguraLinux'ta şu anda bir **CLA yoktur**; DCO tabanlı katkı modeli uygulanır. Gelecekte CLA benimsenmesi, çift lisanslama veya geniş kapsamlı yeniden lisanslama ancak ayrı bir proje kararı ve açık katkıcı onayı ile yapılabilir.
- **Mevcut uygulama durumu:** Bu ilk aşamada DCO yalnızca belgelenmiş bir katkı beklentisidir; zorunlu DCO botu veya branch protection engeli henüz etkinleştirilmemiştir.
