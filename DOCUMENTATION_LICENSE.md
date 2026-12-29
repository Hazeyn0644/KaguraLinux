# KaguraLinux Documentation License

This document defines the licensing boundary between **original KaguraLinux software code**, **original maintainer-authored documentation prose**, **third-party content**, **brand assets**, and **existing external contributions**.

## License Summary

- **Documentation prose license (covered files only):** **Creative Commons Attribution 4.0 International (CC BY 4.0)**
  - Human-readable summary: <https://creativecommons.org/licenses/by/4.0/>
  - Canonical legal code: <https://creativecommons.org/licenses/by/4.0/legalcode>
  - *(The Creative Commons legal text is linked above rather than copied or modified here.)*
- **Software code license:** Original KaguraLinux software code is governed by the license specified in [LICENSE](LICENSE) and any applicable file-level copyright/license notices. (Any proposed licensing update, such as `GPL-3.0-or-later`, is tracked separately and is **not** assumed to be active on `main` until adopted.) **CC BY 4.0 does NOT apply to software source code.**

## Complete License Matrix

| Category | Applicable License | Notes |
| --- | --- | --- |
| **Original KaguraLinux software code** | License in [LICENSE](LICENSE) & file-level notices | Software source code, build scripts, and packaging code; never CC BY 4.0. Any planned license transition is separate from current `main`. |
| **Original maintainer-authored documentation prose** (listed below) | **CC BY 4.0** | Original prose text only, where ownership and licensing authority are clear (excluding embedded code, quotes, and third-party text). |
| **Executable code, scripts, and code samples** inside documentation | Applicable software license | Code blocks and shell commands remain under their applicable software license, not CC BY 4.0. |
| **Third-party assets and components** | Their respective licenses | Themes, icons, fonts, upstream text, screenshots, and embedded third-party content. |
| **Logos, trademarks, and brand identity** | Asset-specific copyright license; trademark rights remain separate | This document grants no blanket CC BY 4.0 license or trademark permission for brand assets. Check the copyright license and provenance of each asset individually. |
| **Existing external contributions** | Previously applicable license | Preserved without retroactive relicensing. |

## Scope of CC BY 4.0 (Covered Prose Only)

For the original maintainer-authored documentation files listed under **Explicitly Licensed Under CC BY 4.0** below, you are permitted to:

- **Share:** Copy and redistribute the prose in any medium or format, including **commercial reuse**.
- **Adapt:** Remix, transform, and build upon the prose for any purpose, including **commercial use**.

Under the following terms:

- **Attribution:** Give appropriate credit to **KaguraLinux** / **Hamza Baybars Boyraz (`Hazeyn0644`)**, link to the repository and to <https://creativecommons.org/licenses/by/4.0/>, and indicate if changes were made.
- **No additional restrictions:** Do not apply legal terms or technological measures that legally restrict others from doing anything the license permits.

## File-Level Ownership & License Classification

Git commit history (`git log --follow`) is used as a **review signal**, not as sole conclusive proof of copyright ownership. Any quoted, adapted, or third-party text embedded inside a listed file remains outside CC BY 4.0 and subject to its original rights and notices.

### Explicitly Licensed Under CC BY 4.0 (Original Prose Only — `MAINTAINER_OWNED`)

| File / Path | Classification | Notes |
| --- | --- | --- |
| `DOCUMENTATION_LICENSE.md` | `MAINTAINER_OWNED` | Original prose under CC BY 4.0. |
| `GOVERNANCE.md` | `MAINTAINER_OWNED` | Original prose under CC BY 4.0. |
| `CONTRIBUTING.md` | `MAINTAINER_OWNED` | Original prose under CC BY 4.0; code/command examples remain under the applicable software license. |
| `SECURITY.md` | `MAINTAINER_OWNED` | Original prose under CC BY 4.0; command examples remain under the applicable software license. |
| `.github/PULL_REQUEST_TEMPLATE.md` | `MAINTAINER_OWNED` | Original template prose under CC BY 4.0. |
| `AGENTS.md` | `MAINTAINER_OWNED` | Original repository guidance prose under CC BY 4.0. |
| `release-notes/netinstall-v1.0.md` | `MAINTAINER_OWNED` | Original release-notes prose under CC BY 4.0; code snippets excluded. |
| `release-notes/v1.0.0.md` – `release-notes/v1.3.0.md` | `MAINTAINER_OWNED` | Original release-notes prose under CC BY 4.0; code snippets excluded. |
| `docs/marketing/launch-kit.md` | `MAINTAINER_OWNED` | Original promotional prose under CC BY 4.0; historical archive, code blocks, quotes, and third-party brand names/text excluded. |

### Explicitly Excluded from CC BY 4.0

| File / Path | Classification | Reason |
| --- | --- | --- |
| `README.md` | `MIXED_AUTHORED` | Includes external contribution (`a712b0b` by `netIwahu` / `Asil`); excluded until ownership and licensing history are reconciled. |
| `docs/*.html`, `docs/kagusearch/index.html` | `MIXED_AUTHORED` | Website source code containing `netIwahu` PR #5/#6/#7 contributions; excluded as a whole. |
| `docs/style.css`, `docs/app.js` | `MIXED_AUTHORED` | Website source code containing `netIwahu` PR #5/#6/#7 contributions; excluded as a whole. |
| `docs/demo.js` | `MAINTAINER_OWNED` (Software) | Executable JavaScript source code; excluded from CC BY 4.0. |
| `DCO` | `THIRD_PARTY_CONTENT` | Verbatim Linux Foundation Developer Certificate of Origin 1.1 text (must not be modified). |
| `LICENSE` | `SOFTWARE_LICENSE_INSTRUMENT` | KaguraLinux's own software-license notice; excluded from the CC BY 4.0 documentation-prose grant. |
| `docs/assets/**`, `assets/**` | `MEDIA_ASSETS` / `NEEDS_REVIEW` | Images, screenshots, logos, wallpapers, and embedded media are not presumed to be either third-party or maintainer-owned. Each asset requires an individual source, provenance, and license review; none receives a blanket CC BY 4.0 grant here. |

## Historical Contribution Protection

This document applies only to the original maintainer-authored prose explicitly listed above. It does **not** retroactively relicense external contributions (including historical `netIwahu` contributions under prior `GPL-3.0` terms), does **not** transfer copyright ownership, and does **not** supersede third-party license notices.
