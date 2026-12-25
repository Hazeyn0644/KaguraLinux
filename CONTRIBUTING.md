# Contributing to KaguraLinux

Thank you for your interest in contributing to **KaguraLinux** — a lightweight, Debian 13 (`trixie`) based desktop distribution (`amd64` + `i386` multiarch) designed for systems ranging from Intel Core 2 Duo (`x86_64-v1`, Legacy BIOS) to modern UEFI hardware, with a 1990s Windows & Y2K aesthetic.

## Contribution Model

KaguraLinux currently follows a **Community Contributor** model:

1. **Fork** this repository to your own GitHub account.
2. Create a focused **feature/fix/docs branch** from `main`.
3. Open a **Pull Request (PR)** targeting `main`.

> **Governance note:** Project creator and lead developer **Hamza Baybars Boyraz (`Hazeyn0644`)** retains final approval authority over architecture, roadmap, security policy, PR merges, and releases. Submitting contributions does not automatically grant maintainer or admin permissions.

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
- **Licensing:** Original KaguraLinux software code is licensed under **GPL-3.0-or-later** (see [LICENSE](LICENSE)). Third-party components and assets are not relicensed by this choice; preserve their original notices and review [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [ASSET_PROVENANCE.md](ASSET_PROVENANCE.md). Do not submit third-party assets, fonts, icons, sounds, or code without clear license compatibility and attribution.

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
