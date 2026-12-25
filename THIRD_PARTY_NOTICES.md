# Third-Party Notices

This document records third-party software and media referenced, fetched, or
made available by KaguraLinux. It is not a substitute for the copyright and
license files shipped by individual upstream packages.

## KaguraLinux license boundary

Original KaguraLinux software code is licensed under GNU GPL version 3 or,
at the recipient's option, any later version (SPDX: `GPL-3.0-or-later`).
This does **not** relicense independent third-party components, firmware,
fonts, icons, themes, applications, or media assets. Each such component
retains its own copyright and license.

## Debian 13 (Trixie) base and installed packages

KaguraLinux is based on Debian 13 (Trixie). Its build configuration enables
the Debian archive areas `main`, `contrib`, `non-free`, and
`non-free-firmware`. The ISO package lists include Debian packages such as
Xfce, LightDM, Firefox ESR, Audacious, Calamares, Plymouth, DejaVu fonts and
Liberation fonts, along with device firmware packages.

KaguraLinux does not relicense those Debian packages. Their individual
copyright and license terms are authoritative. On an installed system,
consult `/usr/share/doc/<package>/copyright`. In particular, packages from
`contrib`, `non-free`, or `non-free-firmware` must not be assumed to be
GPL-licensed or freely redistributable under the KaguraLinux license.

## Chicago95 theme, icons, and cursors

- Upstream project: https://github.com/grassmunk/Chicago95
- Pinned upstream commit used by the build scripts:
  `5da19b8b1e2a886ebf6628403023d5fac3acc3ee`
- The upstream README states a repository-level `GPL-3.0+/MIT` notice:
  https://github.com/grassmunk/Chicago95/blob/5da19b8b1e2a886ebf6628403023d5fac3acc3ee/README.md
- At this pinned revision, the repository root has no `LICENSE` or
  `COPYING` file. The root `CREDITS` file names Grassmunk, AdrianoML, and
  EMH-Mark-I, but does not map individual files or directories to authors or
  license terms.
- The repository-level expression is therefore not treated here as a
  file-level license map. One explicitly MIT-licensed component located during
  this audit is the separate `Lightdm/Chicago95` greeter
  ([README](https://github.com/grassmunk/Chicago95/blob/5da19b8b1e2a886ebf6628403023d5fac3acc3ee/Lightdm/Chicago95/README.md),
  [LICENSE](https://github.com/grassmunk/Chicago95/blob/5da19b8b1e2a886ebf6628403023d5fac3acc3ee/Lightdm/Chicago95/LICENSE)).
  KaguraLinux's build hook does **not** copy that LightDM WebKit greeter
  directory, so its MIT notice does not resolve the licenses of the theme,
  icon, or cursor directories that KaguraLinux does use.

### Exact Chicago95 paths used by KaguraLinux

The pinned Git tree contains the following file counts in the relevant
upstream directories. These are inventory counts, not counts of independently
licensed works.

| Upstream path | Pinned files | KaguraLinux use |
|---|---:|---|
| `Theme/Chicago95/` | 654 | Copied into `/usr/share/themes/Chicago95` |
| `Icons/Chicago95/` | 15,776 | Copied into `/usr/share/icons/Chicago95` |
| `Cursors/Chicago95_Emerald/` | 185 | Copied into `/usr/share/icons/Chicago95_Emerald` |
| `Cursors/Chicago95_Standard_Cursors/` | 226 | Build-time source for a locally repaired cursor theme |
| `Cursors/Chicago95_Animated_Hourglass_Cursors/` | 227 | Build-time source for a locally repaired cursor theme |

The exact copy and derivation behavior is defined by
[`020-chicago95-theme.hook.chroot`](config/hooks/live/020-chicago95-theme.hook.chroot)
and [`patch-win95-cursors.py`](build/patch-win95-cursors.py).

### Findings in the pinned theme directory

The complete `Theme/Chicago95` directory is copied, so notices within
subdirectories remain relevant even where KaguraLinux's default Xfce session
does not actively use that component.

- `Theme/Chicago95/xfwm4/themerc` identifies the Xfwm4 theme as
  `GPL-3.0+`.
- `Theme/Chicago95/metacity-1/metacity-theme-1.xml` contains a GNU GPL
  notice allowing version 2 or any later version. Its embedded attribution
  names Srivatsa Kanchi (2007) and Perberos (2010), and says it was modified
  from a WinME theme by Perberos.
- `Theme/Chicago95/gnome-shell/_common.scss` contains an LGPL-2.1 notice and
  copyright/derivation statements for Red Hat, Intel/Mx, and Christian Medel
  (Elbullazul)/Offensive Security. The generated
  `gnome-shell/gnome-shell.css` also carries that notice.
- The checked GTK2/GTK3 and Cinnamon theme headers contain author or
  derivation comments, but do not provide a clear license declaration in
  those checked headers. Their terms must not be inferred from the Xfwm4
  file's GPL notice.

Relevant pinned upstream files:
- [Xfwm4 notice](https://github.com/grassmunk/Chicago95/blob/5da19b8b1e2a886ebf6628403023d5fac3acc3ee/Theme/Chicago95/xfwm4/themerc)
- [Metacity notice](https://github.com/grassmunk/Chicago95/blob/5da19b8b1e2a886ebf6628403023d5fac3acc3ee/Theme/Chicago95/metacity-1/metacity-theme-1.xml)
- [GNOME Shell source and notice](https://github.com/grassmunk/Chicago95/blob/5da19b8b1e2a886ebf6628403023d5fac3acc3ee/Theme/Chicago95/gnome-shell/_common.scss)

### Findings in the icon directory

- The pinned `Icons/Chicago95` tree contains 15,776 files, including 2,196
  SVG files. No directory-level `LICENSE`, `COPYING`, or `NOTICE` file
  was found in that directory.
- Its `index.theme` file identifies the theme but does not state a license.
- The upstream README describes the icons as extending an icon theme started
  with Classic95, but does not provide a per-icon source or license map.
- A spot-check of representative SVGs (including application, folder, and
  action icons) found basic RDF format/type metadata but no embedded
  `dc:creator`, `dc:rights`, or `cc:license` declaration in those samples.
  This is a sample finding, not a completed review of all 2,196 SVGs.
- Application icons and marks may also require separate provenance and
  trademark review; a filename or application identity alone does not
  establish who created the artwork or what rights were granted.

### Findings in the cursor directories

The upstream installation guide describes Standard Cursors and Animated
Hourglass Cursors as original Windows 95 cursor themes, and describes Emerald
as a separate 3D cursor theme. See the pinned
[upstream cursor documentation](https://github.com/grassmunk/Chicago95/blob/5da19b8b1e2a886ebf6628403023d5fac3acc3ee/INSTALL.md#cursors).

- The copied `Chicago95_Emerald` directory has no per-directory
  `LICENSE`, `COPYING`, or `NOTICE` file in the pinned tree; its
  `index.theme` contains only the theme name and description.
- The Standard and Animated Hourglass directories are not copied verbatim
  by KaguraLinux. `build/patch-win95-cursors.py` reads their upstream
  `cursors/` assets, changes selected pixel values to repair ARGB behavior,
  and writes two derived cursor themes. The source directories likewise have
  no per-directory license file in the pinned tree.
- The upstream guide's description of these as original Windows 95 cursors
  does not itself identify the copyright owner or grant a redistribution
  license. Their asset-level source and rights remain to be confirmed.

### Current audit status and required follow-up

**No single blanket license is asserted here for the complete Chicago95 tree
or for the specific directories KaguraLinux imports.** The upstream
`GPL-3.0+/MIT` README statement, without a scope map, does not establish
that every imported icon, cursor, or theme subcomponent may be redistributed
under one common license.

Before assigning Debian copyright stanzas or representing all these files as
GPL-3.0-or-later, KaguraLinux needs either:

1. a written, component-specific clarification from the upstream maintainer
   identifying the applicable license and attribution requirements for the
   exact imported paths; or
2. replacement/removal of any assets whose provenance or redistribution
   rights cannot be substantiated.

Until then, preserve embedded upstream notices, do not add blanket
GPL-3.0-or-later notices to the imported Chicago95 directories, and do not
assume that public availability on GitHub is itself permission to redistribute.
This section records a source and notice audit; it is not a legal opinion.
## GitHub Actions

- `actions/checkout` is used by KaguraLinux workflows (v7 in CI and v4 in
  release workflows).
- Upstream repository: https://github.com/actions/checkout
- License: MIT. The upstream LICENSE file is authoritative:
  https://github.com/actions/checkout/blob/main/LICENSE

## KaguStore external application catalog

KaguStore's catalog contains 55 APT package entries, 16 Flathub application
IDs, and one AppImage entry. The catalog describes applications and their
sources; it does not contain the Flathub application binaries.

Applications fetched from Debian or Flathub remain under their respective
upstream licenses. Their inclusion in the catalog does not make them part of
the KaguraLinux GPL-3.0-or-later code license.

### AnimeciX AppImage entry

- Catalog source: `RamazanMuslu/animecix-linux`
- Upstream project: https://github.com/CaptainSP/animecix-desktop
- The inspected README and `package.json` say only `GPL`; neither states a
  GPL version, and no standalone LICENSE file was found in the inspected
  repositories.
- Status: **license version and exact distribution terms unverified**.
  KaguraLinux does not claim ownership or relicense this application. The
  upstream author should clarify the applicable GPL version before
  KaguraLinux mirrors, bundles, or redistributes the AppImage.

## Fonts and firmware

DejaVu and Liberation font packages are installed from Debian repositories;
they are not authored by KaguraLinux. Firmware packages are selected from
Debian's firmware archive areas and retain their individual license terms.
Consult the corresponding Debian package copyright files.

## Audio generation

The four KaguraLinux system WAV files are generated by the in-repository
`build/generate-retro-sounds.py` script. Their binary Git blob hashes were
reproduced exactly from that script during the licensing audit; no external
audio sample is referenced by the generator. See ASSET_PROVENANCE.md.


## Custom Debian package copyright files

The following original-code-oriented KaguraLinux packages now install a
Debian-format copyright notice at
`/usr/share/doc/<package>/copyright`:

- `kagura-about`
- `kagura-classic-apps`
- `kagura-control`
- `kagura-greeter`
- `kagura-guard`
- `kagura-monitor`
- `kagura-profile-lite`
- `kagura-profile-modern`
- `kagura-profile-standard`
- `kagura-store`
- `kagura-updater`
- `kagura-welcome`
- `kagura-wine`

The following packages are intentionally not given a blanket
GPL-3.0-or-later copyright notice yet:

- `kaguralinux-base`: contains third-party Chicago95 themes/icons/cursors
  and wallpaper/logo-derived media that require component-specific notices.
- `kagura-sounds`: contains original synthesized audio assets, but a
  separate license for the WAV files has not yet been selected.
- `kaguralinux-keyring`: contains public OpenPGP archive-key material and
  APT source configuration; it needs a narrowly scoped notice rather than
  an automatic software-code license assertion.

These exclusions are deliberate; they are not evidence that the packages
lack copyright or license obligations.
