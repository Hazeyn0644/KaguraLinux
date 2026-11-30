"""Win98 Horizontal Gradient Titlebar & 16 Color Schemes Engine for KaguraLinux."""

import json
import os
import shutil
import subprocess

from common import is_turkish, run_output, xfconf_set

SYSTEM_C95_XFWM4 = "/usr/share/themes/Chicago95/xfwm4"
USER_THEMES_DIR = os.path.expanduser("~/.themes")
LOCAL_THEMES_DIR = os.path.expanduser("~/.local/share/themes")
THEME_NAME = "Kagu98-Active"
APPEARANCE_STATE = os.path.expanduser("~/.config/kaguralinux/appearance.json")
GTK3_USER_CSS = os.path.expanduser("~/.config/gtk-3.0/gtk.css")

SCHEMES: tuple[dict, ...] = (
    {
        "id": "win98_std",
        "name_tr": "Windows 98 Standart (Gradyan)",
        "name_en": "Windows 98 Standard (Gradient)",
        "active_1": "#000080",
        "active_2": "#1084d0",
        "active_text": "#ffffff",
        "inactive_1": "#808080",
        "inactive_2": "#b5b5b5",
        "inactive_text": "#d4d0c8",
        "face": "#c0c0c0",
        "desktop": "#008080",
    },
    {
        "id": "win95_classic",
        "name_tr": "Windows 95 Klasik (Düz Lacivert)",
        "name_en": "Windows 95 Classic (Solid Navy)",
        "active_1": "#000080",
        "active_2": "#000080",
        "active_text": "#ffffff",
        "inactive_1": "#808080",
        "inactive_2": "#808080",
        "inactive_text": "#c0c0c0",
        "face": "#c0c0c0",
        "desktop": "#008080",
    },
    {
        "id": "osakitasann",
        "name_tr": "Osakitasann Gökyüzü (Kagura)",
        "name_en": "Osakitasann Sky (Kagura)",
        "active_1": "#103c78",
        "active_2": "#3a8dde",
        "active_text": "#ffffff",
        "inactive_1": "#6b8299",
        "inactive_2": "#a8c0d8",
        "inactive_text": "#e6eef8",
        "face": "#d4d0c8",
        "desktop": "#3a6ea5",
    },
    {
        "id": "brick",
        "name_tr": "Tuğla (Brick)",
        "name_en": "Brick",
        "active_1": "#800000",
        "active_2": "#c86038",
        "active_text": "#ffffff",
        "inactive_1": "#807060",
        "inactive_2": "#b8a898",
        "inactive_text": "#e8e0d8",
        "face": "#c2bfa5",
        "desktop": "#420000",
    },
    {
        "id": "desert",
        "name_tr": "Çöl (Desert)",
        "name_en": "Desert",
        "active_1": "#008080",
        "active_2": "#84b0a0",
        "active_text": "#ffffff",
        "inactive_1": "#a28d68",
        "inactive_2": "#c8b99c",
        "inactive_text": "#f0ead8",
        "face": "#d5ccbb",
        "desktop": "#a28d68",
    },
    {
        "id": "eggplant",
        "name_tr": "Patlıcan (Eggplant)",
        "name_en": "Eggplant",
        "active_1": "#588078",
        "active_2": "#90b0a8",
        "active_text": "#ffffff",
        "inactive_1": "#806080",
        "inactive_2": "#b098b0",
        "inactive_text": "#d8c8d8",
        "face": "#a898a8",
        "desktop": "#400040",
    },
    {
        "id": "lilac",
        "name_tr": "Leylak (Lilac)",
        "name_en": "Lilac",
        "active_1": "#5a4ea4",
        "active_2": "#a8a0e0",
        "active_text": "#ffffff",
        "inactive_1": "#808080",
        "inactive_2": "#b4b4c8",
        "inactive_text": "#dcdce8",
        "face": "#b2b2c8",
        "desktop": "#4a3f80",
    },
    {
        "id": "maple",
        "name_tr": "Akçaağaç (Maple)",
        "name_en": "Maple",
        "active_1": "#800000",
        "active_2": "#d8a020",
        "active_text": "#ffffff",
        "inactive_1": "#c0a040",
        "inactive_2": "#e0c878",
        "inactive_text": "#f8f0d8",
        "face": "#e6d8ae",
        "desktop": "#6c3614",
    },
    {
        "id": "marine",
        "name_tr": "Deniz Mavisi (Marine)",
        "name_en": "Marine (High Color)",
        "active_1": "#000080",
        "active_2": "#009888",
        "active_text": "#ffffff",
        "inactive_1": "#608880",
        "inactive_2": "#9cc0b8",
        "inactive_text": "#c8e0d8",
        "face": "#88c0b8",
        "desktop": "#004040",
    },
    {
        "id": "plum",
        "name_tr": "Erik (Plum)",
        "name_en": "Plum (High Color)",
        "active_1": "#483f60",
        "active_2": "#9884a8",
        "active_text": "#ffffff",
        "inactive_1": "#786058",
        "inactive_2": "#a89088",
        "inactive_text": "#d8ccc8",
        "face": "#b09890",
        "desktop": "#402840",
    },
    {
        "id": "pumpkin",
        "name_tr": "Balkabağı (Pumpkin)",
        "name_en": "Pumpkin",
        "active_1": "#800080",
        "active_2": "#c848a0",
        "active_text": "#ffffff",
        "inactive_1": "#c89030",
        "inactive_2": "#e0b868",
        "inactive_text": "#f8edd0",
        "face": "#d8be80",
        "desktop": "#6c2800",
    },
    {
        "id": "rainy_day",
        "name_tr": "Yağmurlu Gün (Rainy Day)",
        "name_en": "Rainy Day",
        "active_1": "#4f657d",
        "active_2": "#8ca8c4",
        "active_text": "#ffffff",
        "inactive_1": "#607080",
        "inactive_2": "#98a8b8",
        "inactive_text": "#d8e0e8",
        "face": "#b0bcc8",
        "desktop": "#2e4458",
    },
    {
        "id": "rose",
        "name_tr": "Gül Kurusu (Rose)",
        "name_en": "Rose",
        "active_1": "#9f6070",
        "active_2": "#d8a0b0",
        "active_text": "#ffffff",
        "inactive_1": "#a09094",
        "inactive_2": "#cbbec2",
        "inactive_text": "#f0e8eb",
        "face": "#cfafb7",
        "desktop": "#643c48",
    },
    {
        "id": "slate",
        "name_tr": "Arduvaz (Slate)",
        "name_en": "Slate",
        "active_1": "#557fa0",
        "active_2": "#94b4d0",
        "active_text": "#ffffff",
        "inactive_1": "#808080",
        "inactive_2": "#a8b4c0",
        "inactive_text": "#d0d8e0",
        "face": "#b0bcc8",
        "desktop": "#354a5c",
    },
    {
        "id": "spruce",
        "name_tr": "Ladin (Spruce)",
        "name_en": "Spruce",
        "active_1": "#589070",
        "active_2": "#98c8a8",
        "active_text": "#ffffff",
        "inactive_1": "#789888",
        "inactive_2": "#a8c0b4",
        "inactive_text": "#d8e8e0",
        "face": "#a8c4b4",
        "desktop": "#284c38",
    },
    {
        "id": "high_contrast",
        "name_tr": "Yüksek Karşıtlık Siyah (High Contrast)",
        "name_en": "High Contrast Black",
        "active_1": "#800080",
        "active_2": "#c000c0",
        "active_text": "#ffffff",
        "inactive_1": "#008000",
        "inactive_2": "#00b000",
        "inactive_text": "#ffffff",
        "face": "#c0c0c0",
        "desktop": "#000000",
    },
)

SCHEME_BY_ID = {s["id"]: s for s in SCHEMES}


def _hex_to_ints(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) != 6:
        return (0, 0, 128)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _lerp_hex(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = _hex_to_ints(c1)
    r2, g2, b2 = _hex_to_ints(c2)
    r = int(round(r1 + (r2 - r1) * t))
    g = int(round(g1 + (g2 - g1) * t))
    b = int(round(b1 + (b2 - b1) * t))
    return f"#{r:02X}{g:02X}{b:02X}"


def _write_title_xpm(
    dest_path: str,
    width: int,
    c1: str,
    c2: str,
    border_hex: str,
    face_hex: str,
) -> None:
    """Write a 24px-tall Chicago95-compatible XPM title slice with true horizontal RGB gradient."""
    palette_chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%^&*()-_=+[]{}|;:,./<>?~"
    cols = min(width, len(palette_chars))
    step_colors: list[str] = []
    for x in range(width):
        t = (x / max(1, width - 1)) if width > 1 else 0.0
        step_colors.append(_lerp_hex(c1, c2, t))

    unique_colors = list(dict.fromkeys(step_colors))
    # Map each unique gradient color to a clean 2-char symbol so width can scale freely
    sym_map: dict[str, str] = {}
    for idx, hx in enumerate(unique_colors):
        a = palette_chars[idx // len(palette_chars)]
        b = palette_chars[idx % len(palette_chars)]
        sym_map[hx] = f"{a}{b}"

    lines = [
        "/* XPM */",
        f'static char * {os.path.basename(dest_path).replace("-", "_").replace(".", "_")}[] = {{',
        f'"{width} 24 {len(unique_colors) + 5} 2",',
        '"  \tc None",',
        '"++\tc #FFFFFF s active_hilight_2",',
        f'"@@\tc {face_hex}",',
        '"##\tc #808080 s active_hilight_1",',
        f'"&&\tc {border_hex}",',
    ]
    for hx, sym in sym_map.items():
        lines.append(f'"{sym}\tc {hx}",')

    row_top_dark = "##" * width
    row_top_light = "++" * width
    row_border = "&&" * width
    row_face = "@@" * width
    row_grad = "".join(sym_map[hx] for hx in step_colors)

    rows = [
        row_top_dark,
        row_top_light,
        row_border,
        row_face,
    ] + [row_grad] * 18 + [
        row_face,
        row_face,
    ]
    for i, r in enumerate(rows):
        suffix = "};" if i == len(rows) - 1 else ","
        lines.append(f'"{r}"{suffix}')

    with open(dest_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def _write_fallback_xfwm4_base(xfwm_dir: str, face_hex: str) -> None:
    """Create minimal valid 24px corner/side/button XPMs if Chicago95 isn't installed in test env."""
    corner = "\n".join([
        "/* XPM */",
        'static char * corner_xpm[] = {',
        '"4 24 4 1",',
        '" \tc None",',
        '"+\tc #FFFFFF",',
        f'"@\tc {face_hex}",',
        '"#\tc #808080",',
        '"####",',
        '"++++",',
    ] + ['"#@@@"'] * 22) + "};\n"

    for suffix in ("active", "inactive"):
        for side in ("top-left", "top-right"):
            p = os.path.join(xfwm_dir, f"{side}-{suffix}.xpm")
            if not os.path.exists(p):
                with open(p, "w", encoding="utf-8") as f:
                    f.write(corner)
        for edge, wh in (("left", "4 4"), ("right", "4 4"), ("bottom", "4 4")):
            p = os.path.join(xfwm_dir, f"{edge}-{suffix}.xpm")
            if not os.path.exists(p):
                with open(p, "w", encoding="utf-8") as f:
                    f.write(
                        f'/* XPM */\nstatic char * e[] = {{\n"{wh} 1 1",\n"@\tc {face_hex}",\n'
                        + ",\n".join(['"@@@@"'] * 3) + ',\n"@@@@"};\n'
                    )


def load_appearance_state(target_home: str | None = None) -> dict:
    default = {
        "scheme_id": "win98_std",
        "gradient": True,
        "active_1": "#000080",
        "active_2": "#1084d0",
        "title_font": run_output(["xfconf-query", "-c", "xfwm4", "-p", "/general/title_font"]) or "Sans Bold 9",
    }
    state_path = (
        os.path.join(target_home, ".config/kaguralinux/appearance.json")
        if target_home
        else APPEARANCE_STATE
    )
    try:
        with open(state_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                default.update(data)
    except Exception:
        pass
    return default


def _update_user_gtk_css(c1: str, c2: str, active_text: str, gradient: bool) -> None:
    begin_mark = "/* BEGIN KAGU98 SCHEME */"
    end_mark = "/* END KAGU98 SCHEME */"
    grad_css = (
        f"linear-gradient(to right, {c1}, {c2})"
        if gradient
        else c1
    )
    block = (
        f"{begin_mark}\n"
        f".kagu98-grad-bar {{\n"
        f"  background-image: {grad_css};\n"
        f"  color: {active_text};\n"
        f"}}\n"
        f"#kagura-cp-view:selected,\n"
        f".kagu-list:selected,\n"
        f".kagu-list row:selected,\n"
        f".kagu-tree:selected {{\n"
        f"  background-color: {c1};\n"
        f"  color: {active_text};\n"
        f"}}\n"
        f"{end_mark}\n"
    )
    os.makedirs(os.path.dirname(GTK3_USER_CSS), exist_ok=True)
    existing = ""
    if os.path.exists(GTK3_USER_CSS):
        try:
            with open(GTK3_USER_CSS, "r", encoding="utf-8") as f:
                existing = f.read()
        except OSError:
            existing = ""
    if begin_mark in existing and end_mark in existing:
        pre = existing.split(begin_mark, 1)[0]
        post = existing.split(end_mark, 1)[1].lstrip("\n")
        new_css = pre + block + post
    else:
        sep = "\n" if existing and not existing.endswith("\n") else ""
        new_css = existing + sep + block
    with open(GTK3_USER_CSS, "w", encoding="utf-8") as f:
        f.write(new_css)


def apply_scheme(
    scheme_id: str,
    gradient: bool = True,
    custom_c1: str | None = None,
    custom_c2: str | None = None,
    title_font: str | None = None,
    target_home: str | None = None,
) -> tuple[bool, str]:
    """Generate ~/.themes/Kagu98-Active/xfwm4 with Win98 gradients and activate it live."""
    scheme = SCHEME_BY_ID.get(scheme_id, SCHEMES[0])
    c1 = custom_c1 or scheme["active_1"]
    c2 = (custom_c2 or scheme["active_2"]) if gradient else c1
    in1 = scheme["inactive_1"]
    in2 = scheme["inactive_2"] if gradient else in1
    face = scheme["face"]

    themes_root = os.path.join(target_home, ".themes") if target_home else USER_THEMES_DIR
    local_root = os.path.join(target_home, ".local/share/themes") if target_home else LOCAL_THEMES_DIR
    theme_dir = os.path.join(themes_root, THEME_NAME)
    xfwm_dir = os.path.join(theme_dir, "xfwm4")

    os.makedirs(xfwm_dir, exist_ok=True)
    if os.path.isdir(SYSTEM_C95_XFWM4):
        for fname in os.listdir(SYSTEM_C95_XFWM4):
            src = os.path.join(SYSTEM_C95_XFWM4, fname)
            if os.path.isfile(src):
                shutil.copy2(src, os.path.join(xfwm_dir, fname))
    else:
        _write_fallback_xfwm4_base(xfwm_dir, face)

    os.makedirs(local_root, exist_ok=True)
    local_link = os.path.join(local_root, THEME_NAME)
    if not os.path.exists(local_link) and not os.path.islink(local_link):
        try:
            os.symlink(theme_dir, local_link)
        except OSError:
            pass

    # Full-width stretchable 256px horizontal gradient pixmaps (xfwm4 title-active-stretch / title-inactive-stretch)
    _write_title_xpm(os.path.join(xfwm_dir, "title-active-stretch.xpm"), 256, c1, c2, face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-inactive-stretch.xpm"), 256, in1, in2, face, face)

    # Clean endpoint solid fallback tiles (title-1..5)
    _write_title_xpm(os.path.join(xfwm_dir, "title-1-active.xpm"), 5, c1, c1, face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-2-active.xpm"), 5, c1, c1, face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-3-active.xpm"), 5, _lerp_hex(c1, c2, 0.5), _lerp_hex(c1, c2, 0.5), face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-4-active.xpm"), 5, c2, c2, face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-5-active.xpm"), 5, c2, c2, face, face)

    _write_title_xpm(os.path.join(xfwm_dir, "title-1-inactive.xpm"), 5, in1, in1, face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-2-inactive.xpm"), 5, in1, in1, face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-3-inactive.xpm"), 5, _lerp_hex(in1, in2, 0.5), _lerp_hex(in1, in2, 0.5), face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-4-inactive.xpm"), 5, in2, in2, face, face)
    _write_title_xpm(os.path.join(xfwm_dir, "title-5-inactive.xpm"), 5, in2, in2, face, face)

    themerc = (
        f"# KaguraLinux 1.3 Kagu98 Active Theme ({scheme['id']})\n"
        f"active_color_1={c1}\n"
        f"active_color_2={c2}\n"
        f"inactive_color_1={in1}\n"
        f"inactive_color_2={in2}\n"
        f"active_text_color={scheme['active_text']}\n"
        f"inactive_text_color={scheme['inactive_text']}\n"
        f"active_mid_1={face}\n"
        f"inactive_mid_1={face}\n"
        f"active_hilight_1={face}\n"
        f"inactive_hilight_1={face}\n"
        f"active_hilight_2=#ffffff\n"
        f"inactive_hilight_2=#ffffff\n"
        f"active_border_color={face}\n"
        f"inactive_border_color={face}\n"
        f"active_shadow_2=#808080\n"
        f"inactive_shadow_2=#808080\n"
        f"active_shadow_1=#000000\n"
        f"inactive_shadow_1=#000000\n"
        f"active_mid_2=#000000\n"
        f"inactive_mid_2=#000000\n"
        f"button_layout=O|HMC\n"
        f"button_offset=2\n"
        f"button_spacing=0\n"
        f"full_width_title=true\n"
        f"maximized_offset=0\n"
        f"show_app_icon=true\n"
        f"title_alignment=left\n"
        f"title_horizontal_offset=2\n"
        f"title_vertical_offset_active=1\n"
        f"title_vertical_offset_inactive=1\n"
        f"frame_border_top=4\n"
    )
    with open(os.path.join(xfwm_dir, "themerc"), "w", encoding="utf-8") as f:
        f.write(themerc)

    state_file = (
        os.path.join(target_home, ".config/kaguralinux/appearance.json")
        if target_home
        else APPEARANCE_STATE
    )
    os.makedirs(os.path.dirname(state_file), exist_ok=True)
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(
            {
                "scheme_id": scheme["id"],
                "gradient": bool(gradient),
                "active_1": c1,
                "active_2": c2,
                "title_font": title_font or "Sans Bold 9",
            },
            f,
            indent=2,
        )

    if not target_home:
        _update_user_gtk_css(c1, c2, scheme["active_text"], gradient)
        # Toggle through Chicago95 so xfwm4 reloads the updated XPM assets immediately
        xfconf_set("xfwm4", "/general/theme", "Chicago95")
        xfconf_set("xfwm4", "/general/theme", THEME_NAME)
        if title_font:
            xfconf_set("xfwm4", "/general/title_font", title_font)

    msg = (
        f"'{scheme['name_tr']}' uygulandı."
        if is_turkish()
        else f"Applied '{scheme['name_en']}'."
    )
    return True, msg
