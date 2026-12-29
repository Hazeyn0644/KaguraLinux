# KaguraLinux Governance

This document defines the participation roles, decision-making model, and Core Team expectations for **KaguraLinux**. It complements [CONTRIBUTING.md](CONTRIBUTING.md), [DCO](DCO), [DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md), [SECURITY.md](SECURITY.md), and [LICENSE](LICENSE).

## Guiding Principles

- **Transparency:** Decisions affecting technical direction, releases, or community policy are documented publicly in Issues, Pull Requests, or Discussions whenever possible.
- **Least Privilege:** Repository permissions match assigned responsibilities and are granted only when needed.
- **Stewardship:** The Project Lead retains final authority over project direction, architecture, security policy, releases, and maintainer appointments. This model is consistent with [CONTRIBUTING.md](CONTRIBUTING.md).

## Participation Levels

### Community Contributor

Anyone participating constructively in the project.

- May submit issues, bug reports, hardware reports, documentation edits, suggestions, translations, and pull requests.
- Does not require Core Team membership.
- Contributions are reviewed under the project's normal technical, licensing, and quality standards.

### Regular Contributor

A contributor with a track record of helpful, technically sound contributions across issues, testing, documentation, or code.

- May assist with testing, documentation, pull request reviews, and issue triage.
- Does **not** automatically receive repository write permissions.
- May be invited to the Core Team if responsibilities grow and there is mutual agreement.

### Core Team

Trusted contributors who actively maintain one or more specific areas of KaguraLinux (for example: a `kagura-*` application, website/docs, packaging, CI, or hardware/VM testing).

- Takes responsibility for code quality, reviews, testing, documentation, or release preparation within assigned areas.
- Is invited by the Project Lead after demonstrated sustained contribution and mutual agreement.
- There are **no rigid commit-count thresholds or arbitrary activity quotas** for invitation or continued membership.
- Core Team membership is a project responsibility, not a GitHub permission level. Members initially contribute through forks and pull requests. Additional repository access requires mutual agreement and a demonstrated operational need.

### Project Lead

The project creator and lead developer, **Hamza Baybars Boyraz (`Hazeyn0644`)**.

- Retains final authority over project direction, architecture, roadmap, security policy, releases, licensing decisions, and maintainer/Core Team appointments.
- This governance structure does **not** establish a democratic voting system that overrides the Project Lead's stewardship role.

## Core Team Processes

### Invitation & Acceptance

1. The Project Lead extends an invitation privately or in an appropriate project channel, specifying the area(s) of responsibility and whether any additional repository access is needed.
2. The contributor confirms willingness to take on those responsibilities and abide by project policies (including [DCO](DCO) and [SECURITY.md](SECURITY.md)).
3. The Project Lead grants additional repository access only if needed, agreed, and supported by the repository's available permission levels, and records the assignment publicly if desired.

### Responsibilities, Reviews & Communication

- Keep reviews respectful, specific, and focused on technical correctness, low-resource compatibility, security, and documentation accuracy.
- Disclose what was tested and what was **not** tested.
- Coordinate changes that touch shared packaging, `kaguralinux-base`, security mechanisms, CI workflows, or release infrastructure with the Project Lead before merging.
- Never commit secrets, private GPG keys, or unverified third-party assets.

### Permissions & Least Privilege

- KaguraLinux currently uses a personal GitHub repository, which does not support separate Triage or area-scoped Write roles. Collaborator access grants broader repository permissions and will only be granted after appropriate safeguards are in place.
- The Project Lead retains final approval authority. Core Team membership does not automatically grant collaborator access, administrative privileges, release-signing keys, or APT publishing credentials.
- Release signing keys, APT publishing credentials, and GitHub Admin settings remain restricted to the Project Lead unless explicitly delegated for a specific operational need.

### Conflicts of Interest

- Core Team members must disclose any personal, financial, or organizational conflict of interest relevant to a decision or pull request.
- When a conflict exists, the member must recuse themselves from approving or merging the affected change and defer the decision to the Project Lead (or another uninvolved reviewer).

### Voluntary Departure & Removal

- **Voluntary departure:** Any Core Team member may step down or pause responsibilities at any time by notifying the Project Lead. Access permissions are adjusted accordingly without penalty, and the contributor remains welcome as a Regular or Community Contributor.
- **Removal from responsibilities:** The Project Lead may revoke Core Team responsibilities or permissions following serious or repeated violations of project policies, security expectations, or after prolonged uncommunicated inactivity (with respectful prior notice whenever practical).

### Decision Communication & Raising Concerns

- **Communicating decisions:** Technical and policy decisions are communicated publicly in the relevant Issue, Pull Request, or [GitHub Discussion](https://github.com/Hazeyn0644/KaguraLinux/discussions) with clear rationale. Private channels are reserved for security advisories ([SECURITY.md](SECURITY.md)) and sensitive personal/conduct matters.
- **Raising concerns:** Contributors who disagree with a decision or wish to raise a governance concern may comment respectfully in the relevant thread or open a GitHub Discussion asking for reconsideration. The Project Lead reviews good-faith concerns and provides a reasoned response.

## Inbound Contribution & Licensing Boundary

- KaguraLinux uses a **DCO 1.1 inbound contribution model** ([DCO](DCO)), **not** a CLA.
- Submitting contributions does **not** transfer copyright ownership to KaguraLinux. Contributions remain under the license indicated for their respective files (see [LICENSE](LICENSE) and [DOCUMENTATION_LICENSE.md](DOCUMENTATION_LICENSE.md)).
- **Effective date (prospective only):** Effective when this governance PR is merged into `main`. Commit IDs already present before that moment remain exempt (no retroactive history rewriting or relicensing), while new commit IDs first submitted after that moment require DCO `Signed-off-by` sign-off even when added to an older open PR. Editable Git author dates are not used as the sole evidence of exemption.
- Any future CLA, dual-licensing change, or broader relicensing requires a separate project decision and transparent contributor consent.
