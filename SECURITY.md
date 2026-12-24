# Security Policy

Thank you for helping keep **KaguraLinux** and its users safe. This document describes how to report suspected security vulnerabilities responsibly and outlines the current scope and evaluation process.

> **Important notice:** KaguraLinux is an independent open-source project. This policy does not constitute a legal warranty, a formal long-term security support commitment, or a guaranteed response SLA.

## Supported Versions

KaguraLinux has not yet established a formal security support lifecycle. Security fixes depend on the installed package versions and published APT updates rather than the installation media alone. Reports are evaluated primarily against the current public package channel on a best-effort basis:

| Channel / Media | Role | Security Report Evaluation |
| --- | --- | --- |
| **APT Package Channel `1.3.2`** (`kaguralinux-base 1.3.2`) | Current public package distribution channel | Primary target for evaluating reports and delivering fixes (best-effort) |
| **Full Desktop ISO `1.3.0`** (`osakitasann`) | Current downloadable installation media | Security posture depends on installed packages and published APT updates |

**Release status note:**
- **Full Desktop ISO `1.3.2`** is still in development/testing and has **not yet been publicly released**.
- **NetInstall ISO (`netinstall-v1.0`)** is a private testing **Draft** and is **not** a public stable release.

**Older releases & lifecycle policy:** No formal support policy or end-of-life schedule has been announced for earlier releases (`1.0.x`–`1.2.x`). Security reports are prioritized against the current public APT package channel, and no security fixes, backports, or seamless automatic APT upgrade paths are guaranteed for older releases. No fixed support duration or response-time SLA is promised for any version.

## Reporting a Vulnerability

Please report suspected security vulnerabilities **exclusively** through **GitHub Private Vulnerability Reporting**:

- Direct advisory form: <https://github.com/Hazeyn0644/KaguraLinux/security/advisories/new>
- Or open the repository's **Security** tab on GitHub and select **Report a vulnerability**.

**Do not** disclose unpatched vulnerabilities, exploit code, credentials, private keys, or sensitive technical details in public Issues, Discussions, or Pull Requests.

There is no separate security email address published for this project; GitHub Private Vulnerability Reporting is the sole official reporting channel.

## Scope

### In Scope

Vulnerabilities in components maintained directly by KaguraLinux:

- KaguraLinux's own source code and configuration (`packages/`, `config/`, `build/`).
- Native `Kagu*` desktop applications (`kagura-*` packages).
- Debian packaging metadata and maintainer/installation scripts (`DEBIAN/`, hooks, Calamares branding/integration).
- APT repository configuration, keyring packaging, and signing integration.
- ISO build and distribution infrastructure.
- GitHub Actions CI and release workflows (`.github/workflows/`).
- KaguraLinux-specific security, privilege escalation, and permission mechanisms (e.g., polkit policies, `pkexec` usage, AppImage handling, and KaguGuard).

### Upstream Considerations

KaguraLinux is based on **Debian 13 (`trixie`)**. Vulnerabilities purely within unmodified upstream Debian packages should generally be reported to Debian or the relevant upstream project first. However, if a risk is introduced, worsened, or left exposed by KaguraLinux's packaging, defaults, or integration choices, please report it here.

## Reporter Expectations

When submitting a private report, please include as much of the following as reasonably possible:

- **Affected component / package** (e.g., `kagura-store`, `kagura-control`, workflow name, or file path).
- **Affected version** (e.g., output of `cat /etc/os-release` and `dpkg-query -W -f='${Version}\n' <package>`).
- **Security impact** (what an attacker could achieve and any required preconditions).
- **Reproduction steps or Proof of Concept (PoC)** sufficient to confirm the issue.
- **Suggested mitigation or fix** (optional).

Please keep all sensitive details, exploit artifacts, and PoCs inside the private advisory thread until a fix or coordinated disclosure decision is reached.

## Disclosure Process

1. **Report received:** Your submission arrives privately via GitHub Private Vulnerability Reporting.
2. **Triage and verification:** The maintainer reviews the report and attempts to verify the affected component and impact.
3. **Fix preparation:** If the issue is confirmed and in scope, a minimal fix is prepared and reviewed.
4. **Release timing:** Packaging, APT update, or documentation release timing is evaluated based on severity and testing readiness.
5. **Advisory publication:** When appropriate, a coordinated public security advisory is published after users have a practical way to update or mitigate the risk.

KaguraLinux does not currently have a dedicated 24/7 security team, guaranteed CVE assignment, fixed response SLA, or third-party security audit/certification.
