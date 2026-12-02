"""Shared GTK 3, Cairo, xfconf, and Win98 styling helpers for KaguCenter."""

import os
import subprocess
import xml.etree.ElementTree as ET
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gtk  # noqa: E402
import cairo  # noqa: E402

BADGE_PATH = "/usr/share/pixmaps/kaguralinux-badge.png"
SOUND_FLAG = os.path.expanduser("~/.config/kagura-sounds/enabled")

WALLPAPER_DIRS = (
    "/usr/share/backgrounds/kaguralinux",
    os.path.expanduser("~/Pictures/Wallpapers"),
    os.path.expanduser("~/Resimler/Duvar Kağıtları"),
)

WIN98_CSS = b"""
#kagura-cp-view {
    background-color: #ffffff;
    color: #000000;
}
#kagura-cp-view:selected,
.kagu-list:selected,
.kagu-list row:selected,
.kagu-tree:selected {
    background-color: #000080;
    color: #ffffff;
}
#kagura-cp-status,
.kagu-statusbar {
    padding: 3px 6px;
    background-color: #c0c0c0;
    color: #000000;
}
.kagu98-grad-bar {
    background-image: linear-gradient(to right, #000080, #1084d0);
    color: #ffffff;
    padding: 4px 8px;
    font-weight: bold;
}
.kagu98-raised {
    background-color: #c0c0c0;
    color: #000000;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #404040;
    border-bottom: 2px solid #404040;
}
.kagu98-sunken {
    background-color: #ffffff;
    color: #000000;
    border-top: 2px solid #808080;
    border-left: 2px solid #808080;
    border-right: 2px solid #ffffff;
    border-bottom: 2px solid #ffffff;
}
"""


def is_turkish() -> bool:
    lang = os.environ.get("LC_ALL") or os.environ.get("LANG") or ""
    if not lang and os.path.exists("/etc/default/locale"):
        try:
            with open("/etc/default/locale", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("LANG="):
                        lang = line.split("=", 1)[1].strip().strip('"')
                        break
        except OSError:
            pass
    return lang.lower().startswith("tr")


def tr(tr_str: str, en_str: str) -> str:
    return tr_str if is_turkish() else en_str


def run_output(cmd: list[str]) -> str:
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""


def launch(cmd: list[str]) -> None:
    try:
        subprocess.Popen(cmd, start_new_session=True)
    except Exception:
        pass


_XFCONF_XML_CACHE: dict[str, tuple[tuple[float, float], dict[str, str]]] = {}
_XFCONF_MEM_OVERRIDES: dict[tuple[str, str], str] = {}


def _parse_xfconf_xml(xml_path: str, props: dict[str, str]) -> None:
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()

        def walk(node: ET.Element, prefix: str) -> None:
            for child in node:
                if child.tag != "property":
                    continue
                name = child.get("name") or ""
                if not name:
                    continue
                cur_path = f"{prefix}/{name}"
                val = child.get("value")
                if val is not None:
                    props[cur_path] = val
                walk(child, cur_path)

        walk(root, "")
    except Exception:
        pass


def _read_xfconf_xml_map(channel: str) -> dict[str, str]:
    """Parse system + user Xfce XML directly in memory (<5ms, zero subprocesses)."""
    sys_xml = f"/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/{channel}.xml"
    usr_xml = os.path.expanduser(f"~/.config/xfce4/xfconf/xfce-perchannel-xml/{channel}.xml")

    def safe_mtime(path: str) -> float:
        try:
            return os.path.getmtime(path) if os.path.isfile(path) else -1.0
        except OSError:
            return -1.0

    mkey = (safe_mtime(sys_xml), safe_mtime(usr_xml))
    cached = _XFCONF_XML_CACHE.get(channel)
    if cached and cached[0] == mkey:
        return cached[1]

    props: dict[str, str] = {}
    if mkey[0] >= 0.0:
        _parse_xfconf_xml(sys_xml, props)
    if mkey[1] >= 0.0:
        _parse_xfconf_xml(usr_xml, props)

    _XFCONF_XML_CACHE[channel] = (mkey, props)
    return props


def xfconf_get(channel: str, prop: str, default: str = "") -> str:
    mem_key = (channel, prop)
    if mem_key in _XFCONF_MEM_OVERRIDES:
        return _XFCONF_MEM_OVERRIDES[mem_key]
    xml_map = _read_xfconf_xml_map(channel)
    val = xml_map.get(prop, "")
    return val if val != "" else default


def xfconf_set(channel: str, prop: str, value: str | int | bool, vtype: str = "string") -> bool:
    if isinstance(value, bool):
        str_val = "true" if value else "false"
        vtype = "bool"
    else:
        str_val = str(value)
    _XFCONF_MEM_OVERRIDES[(channel, prop)] = str_val
    res = subprocess.run(
        ["xfconf-query", "-c", channel, "-p", prop, "-n", "-t", vtype, "-s", str_val],
        stderr=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        check=False,
    )
    return res.returncode == 0


def load_icon(theme: Gtk.IconTheme, names: tuple[str, ...], size: int = 32) -> GdkPixbuf.Pixbuf:
    for name in names:
        try:
            return theme.load_icon(name, size, 0)
        except Exception:
            continue
    try:
        return theme.load_icon("applications-system", size, 0)
    except Exception:
        return GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, True, 8, size, size)


def hex_to_rgb(hex_str: str) -> tuple[float, float, float]:
    h = hex_str.lstrip("#")
    if len(h) != 6:
        return (0.0, 0.5, 0.5)
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def rgba_to_hex(rgba: Gdk.RGBA) -> str:
    r = max(0, min(255, int(round(rgba.red * 255))))
    g = max(0, min(255, int(round(rgba.green * 255))))
    b = max(0, min(255, int(round(rgba.blue * 255))))
    return f"#{r:02x}{g:02x}{b:02x}"


def apply_win98_css() -> None:
    screen = Gdk.Screen.get_default()
    if not screen:
        return
    provider = Gtk.CssProvider()
    provider.load_from_data(WIN98_CSS)
    Gtk.StyleContext.add_provider_for_screen(
        screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )


def draw_crt_preview(
    cr: cairo.Context,
    width: int,
    height: int,
    image_path: str | None,
    style_idx: int,
    bg_hex: str,
) -> None:
    """Draw a classic beige Win98 CRT monitor showing the live background selection."""
    cr.set_source_rgb(0.75, 0.75, 0.75)
    cr.paint()

    mon_w = min(220, max(160, width - 30))
    mon_h = min(155, max(115, height - 34))
    mx = (width - mon_w) // 2
    my = max(6, (height - mon_h - 24) // 2)

    # Stand neck & base
    cr.set_source_rgb(0.68, 0.68, 0.65)
    cr.rectangle(mx + mon_w // 2 - 22, my + mon_h, 44, 10)
    cr.fill()
    cr.rectangle(mx + mon_w // 2 - 44, my + mon_h + 10, 88, 10)
    cr.fill()
    cr.set_source_rgb(0.35, 0.35, 0.35)
    cr.rectangle(mx + mon_w // 2 - 44, my + mon_h + 19, 88, 2)
    cr.fill()

    # Beige CRT casing with 3D bevel
    cr.set_source_rgb(0.84, 0.82, 0.76)
    cr.rectangle(mx, my, mon_w, mon_h)
    cr.fill()
    cr.set_line_width(2)
    cr.set_source_rgb(0.96, 0.95, 0.91)
    cr.move_to(mx, my + mon_h)
    cr.line_to(mx, my)
    cr.line_to(mx + mon_w, my)
    cr.stroke()
    cr.set_source_rgb(0.45, 0.44, 0.40)
    cr.move_to(mx + mon_w, my)
    cr.line_to(mx + mon_w, my + mon_h)
    cr.line_to(mx, my + mon_h)
    cr.stroke()

    # Screen bezel
    sx, sy, sw, sh = mx + 14, my + 12, mon_w - 28, mon_h - 28
    cr.set_source_rgb(0.25, 0.25, 0.25)
    cr.rectangle(sx - 2, sy - 2, sw + 4, sh + 4)
    cr.fill()

    # Power LED
    cr.set_source_rgb(0.1, 0.85, 0.2)
    cr.rectangle(mx + mon_w - 22, my + mon_h - 10, 6, 4)
    cr.fill()

    # Desktop background inside CRT
    cr.save()
    cr.rectangle(sx, sy, sw, sh)
    cr.clip()
    r, g, b = hex_to_rgb(bg_hex)
    cr.set_source_rgb(r, g, b)
    cr.paint()

    if image_path and style_idx != 0 and os.path.isfile(image_path):
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file(image_path)
            iw, ih = pb.get_width(), pb.get_height()
            if iw > 0 and ih > 0:
                if style_idx == 2:  # Tile
                    tw = max(24, sw // 3)
                    th = max(20, int(tw * ih / iw))
                    scaled = pb.scale_simple(tw, th, GdkPixbuf.InterpType.BILINEAR)
                    for ty in range(sy, sy + sh, th):
                        for tx in range(sx, sx + sw, tw):
                            Gdk.cairo_set_source_pixbuf(cr, scaled, tx, ty)
                            cr.paint()
                elif style_idx == 3:  # Stretch
                    scaled = pb.scale_simple(sw, sh, GdkPixbuf.InterpType.BILINEAR)
                    Gdk.cairo_set_source_pixbuf(cr, scaled, sx, sy)
                    cr.paint()
                elif style_idx == 5:  # Zoom / Fill
                    scale = max(sw / iw, sh / ih)
                    nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
                    scaled = pb.scale_simple(nw, nh, GdkPixbuf.InterpType.BILINEAR)
                    Gdk.cairo_set_source_pixbuf(cr, scaled, sx + (sw - nw) // 2, sy + (sh - nh) // 2)
                    cr.paint()
                elif style_idx == 1:  # Center
                    scale = min(0.75, sw / iw, sh / ih)
                    nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
                    scaled = pb.scale_simple(nw, nh, GdkPixbuf.InterpType.BILINEAR)
                    Gdk.cairo_set_source_pixbuf(cr, scaled, sx + (sw - nw) // 2, sy + (sh - nh) // 2)
                    cr.paint()
                else:  # Scale / Fit (4)
                    scale = min(sw / iw, sh / ih)
                    nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
                    scaled = pb.scale_simple(nw, nh, GdkPixbuf.InterpType.BILINEAR)
                    Gdk.cairo_set_source_pixbuf(cr, scaled, sx + (sw - nw) // 2, sy + (sh - nh) // 2)
                    cr.paint()
        except Exception:
            pass
    cr.restore()


def draw_appearance_preview(
    cr: cairo.Context,
    width: int,
    height: int,
    scheme: dict,
    gradient: bool,
    c1_hex: str,
    c2_hex: str,
) -> None:
    """Draw a live Win98 Inactive + Active overlapping window preview."""
    dr, dg, db = hex_to_rgb(scheme.get("desktop", "#008080"))
    cr.set_source_rgb(dr, dg, db)
    cr.paint()

    face_rgb = hex_to_rgb(scheme.get("face", "#c0c0c0"))
    in_c1 = hex_to_rgb(scheme.get("inactive_1", "#808080"))
    in_c2 = hex_to_rgb(scheme.get("inactive_2", "#a0a0a0"))
    in_txt = hex_to_rgb(scheme.get("inactive_text", "#d4d0c8"))
    ac_c1 = hex_to_rgb(c1_hex)
    ac_c2 = hex_to_rgb(c2_hex if gradient else c1_hex)
    ac_txt = hex_to_rgb(scheme.get("active_text", "#ffffff"))

    def draw_win_frame(x: int, y: int, w: int, h: int, title: str, active: bool) -> None:
        cr.set_source_rgb(*face_rgb)
        cr.rectangle(x, y, w, h)
        cr.fill()
        # Raised outer border
        cr.set_line_width(1)
        cr.set_source_rgb(1, 1, 1)
        cr.move_to(x + 0.5, y + h - 0.5)
        cr.line_to(x + 0.5, y + 0.5)
        cr.line_to(x + w - 0.5, y + 0.5)
        cr.stroke()
        cr.set_source_rgb(0.25, 0.25, 0.25)
        cr.move_to(x + w - 0.5, y + 0.5)
        cr.line_to(x + w - 0.5, y + h - 0.5)
        cr.line_to(x + 0.5, y + h - 0.5)
        cr.stroke()

        # Gradient titlebar
        tx, ty, tw, th = x + 4, y + 4, w - 8, 20
        pat = cairo.LinearGradient(tx, ty, tx + tw, ty)
        if active:
            pat.add_color_stop_rgb(0.0, *ac_c1)
            pat.add_color_stop_rgb(1.0, *ac_c2)
        else:
            pat.add_color_stop_rgb(0.0, *in_c1)
            pat.add_color_stop_rgb(1.0, *(in_c2 if gradient else in_c1))
        cr.set_source(pat)
        cr.rectangle(tx, ty, tw, th)
        cr.fill()

        # Close box on titlebar
        bx, by = tx + tw - 16, ty + 3
        cr.set_source_rgb(*face_rgb)
        cr.rectangle(bx, by, 14, 14)
        cr.fill()
        cr.set_source_rgb(0, 0, 0)
        cr.move_to(bx + 3, by + 3)
        cr.line_to(bx + 11, by + 11)
        cr.move_to(bx + 11, by + 3)
        cr.line_to(bx + 3, by + 11)
        cr.stroke()

        # Title text
        cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(11)
        cr.set_source_rgb(*(ac_txt if active else in_txt))
        cr.move_to(tx + 6, ty + 14)
        cr.show_text(title)

    # Inactive background window
    draw_win_frame(14, 12, width - 85, height - 48, "Inactive Window", False)

    # Active foreground window
    ax, ay, aw, ah = 36, 42, width - 56, height - 54
    draw_win_frame(ax, ay, aw, ah, "Active Window (Win98)", True)

    # Menu strip
    cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(10.5)
    cr.set_source_rgb(0, 0, 0)
    cr.move_to(ax + 8, ay + 36)
    cr.show_text("Normal   Disabled")

    # White client area + OK button
    cx, cy, cw, ch = ax + 6, ay + 42, aw - 12, ah - 48
    cr.set_source_rgb(1, 1, 1)
    cr.rectangle(cx, cy, cw, ch)
    cr.fill()
    cr.set_source_rgb(0.5, 0.5, 0.5)
    cr.rectangle(cx, cy, cw, ch)
    cr.set_line_width(1)
    cr.stroke()

    # Window text & sample button
    cr.set_source_rgb(0, 0, 0)
    cr.move_to(cx + 8, cy + 18)
    cr.show_text("Window Text")

    okx, oky, okw, okh = cx + cw - 66, cy + ch - 28, 56, 20
    cr.set_source_rgb(*face_rgb)
    cr.rectangle(okx, oky, okw, okh)
    cr.fill()
    cr.set_source_rgb(1, 1, 1)
    cr.move_to(okx, oky + okh)
    cr.line_to(okx, oky)
    cr.line_to(okx + okw, oky)
    cr.stroke()
    cr.set_source_rgb(0, 0, 0)
    cr.move_to(okx + okw, oky)
    cr.line_to(okx + okw, oky + okh)
    cr.line_to(okx, oky + okh)
    cr.stroke()
    cr.move_to(okx + 20, oky + 14)
    cr.show_text("OK")


def draw_retro_avatar(kind: str, size: int = 64) -> GdkPixbuf.Pixbuf:
    """Render crisp Cairo pixel-art retro user avatar icon."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    cr = cairo.Context(surf)
    s = size / 64.0

    # Raised tile frame
    bg_map = {
        "pc": (0.0, 0.50, 0.50),
        "key": (0.0, 0.15, 0.48),
        "floppy": (0.18, 0.32, 0.52),
        "cdrom": (0.28, 0.22, 0.45),
        "globe": (0.08, 0.38, 0.56),
        "smiley": (0.85, 0.72, 0.15),
    }
    cr.set_source_rgb(*bg_map.get(kind, (0.0, 0.45, 0.45)))
    cr.paint()

    if kind == "key":
        # Win98 logon security card + gold key
        cr.set_source_rgb(0.92, 0.92, 0.92)
        cr.rectangle(26 * s, 14 * s, 26 * s, 32 * s)
        cr.fill()
        cr.set_source_rgb(0.2, 0.2, 0.2)
        cr.set_line_width(2 * s)
        cr.rectangle(26 * s, 14 * s, 26 * s, 32 * s)
        cr.stroke()
        # 4 color squares on card
        for idx, col in enumerate(((0.85, 0.2, 0.15), (0.2, 0.7, 0.2), (0.15, 0.45, 0.9), (0.95, 0.75, 0.1))):
            cr.set_source_rgb(*col)
            cr.rectangle((33 + (idx % 2) * 7) * s, (21 + (idx // 2) * 7) * s, 6 * s, 6 * s)
            cr.fill()
        # Gold key
        cr.set_source_rgb(1.0, 0.84, 0.1)
        cr.arc(21 * s, 24 * s, 9 * s, 0, 6.283)
        cr.fill()
        cr.set_source_rgb(0.0, 0.15, 0.48)
        cr.arc(21 * s, 24 * s, 4 * s, 0, 6.283)
        cr.fill()
        cr.set_source_rgb(1.0, 0.84, 0.1)
        cr.rectangle(18 * s, 31 * s, 6 * s, 20 * s)
        cr.rectangle(24 * s, 42 * s, 6 * s, 4 * s)
        cr.rectangle(24 * s, 48 * s, 4 * s, 3 * s)
        cr.fill()
    elif kind == "pc":
        cr.set_source_rgb(0.84, 0.82, 0.76)
        cr.rectangle(12 * s, 12 * s, 40 * s, 30 * s)
        cr.rectangle(10 * s, 44 * s, 44 * s, 10 * s)
        cr.fill()
        cr.set_source_rgb(0.05, 0.25, 0.55)
        cr.rectangle(17 * s, 17 * s, 30 * s, 20 * s)
        cr.fill()
        cr.set_source_rgb(0.2, 0.85, 0.3)
        cr.rectangle(42 * s, 47 * s, 6 * s, 4 * s)
        cr.fill()
    elif kind == "floppy":
        cr.set_source_rgb(0.15, 0.2, 0.65)
        cr.rectangle(12 * s, 10 * s, 40 * s, 44 * s)
        cr.fill()
        cr.set_source_rgb(0.82, 0.82, 0.85)
        cr.rectangle(20 * s, 10 * s, 22 * s, 14 * s)
        cr.fill()
        cr.set_source_rgb(0.96, 0.96, 0.94)
        cr.rectangle(17 * s, 30 * s, 30 * s, 20 * s)
        cr.fill()
    elif kind == "cdrom":
        cr.set_source_rgb(0.86, 0.90, 0.94)
        cr.arc(32 * s, 32 * s, 22 * s, 0, 6.283)
        cr.fill()
        cr.set_source_rgb(0.4, 0.75, 0.95)
        cr.move_to(32 * s, 32 * s)
        cr.arc(32 * s, 32 * s, 21 * s, 0.3, 1.4)
        cr.close_path()
        cr.fill()
        cr.set_source_rgb(0.28, 0.22, 0.45)
        cr.arc(32 * s, 32 * s, 6 * s, 0, 6.283)
        cr.fill()
    elif kind == "globe":
        cr.set_source_rgb(0.15, 0.55, 0.92)
        cr.arc(32 * s, 32 * s, 20 * s, 0, 6.283)
        cr.fill()
        cr.set_source_rgb(0.25, 0.78, 0.32)
        cr.arc(26 * s, 26 * s, 8 * s, 0, 6.283)
        cr.arc(39 * s, 36 * s, 7 * s, 0, 6.283)
        cr.fill()
    else:  # smiley
        cr.set_source_rgb(1.0, 0.88, 0.15)
        cr.arc(32 * s, 32 * s, 21 * s, 0, 6.283)
        cr.fill()
        cr.set_source_rgb(0, 0, 0)
        cr.arc(25 * s, 26 * s, 3 * s, 0, 6.283)
        cr.arc(39 * s, 26 * s, 3 * s, 0, 6.283)
        cr.fill()
        cr.set_line_width(3 * s)
        cr.arc(32 * s, 33 * s, 11 * s, 0.25, 2.89)
        cr.stroke()

    return Gdk.pixbuf_get_from_surface(surf, 0, 0, size, size)


def draw_shutdown_pc_icon(size: int = 44) -> GdkPixbuf.Pixbuf:
    """Draw classic Win98 desktop computer + power glow icon for KaguExit."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    cr = cairo.Context(surf)
    s = size / 44.0

    # Desktop tower + CRT
    cr.set_source_rgb(0.84, 0.82, 0.76)
    cr.rectangle(8 * s, 6 * s, 28 * s, 22 * s)
    cr.rectangle(4 * s, 30 * s, 36 * s, 10 * s)
    cr.fill()

    cr.set_source_rgb(0.35, 0.35, 0.35)
    cr.set_line_width(1.5 * s)
    cr.rectangle(8 * s, 6 * s, 28 * s, 22 * s)
    cr.rectangle(4 * s, 30 * s, 36 * s, 10 * s)
    cr.stroke()

    # CRT screen with amber shutdown dot
    cr.set_source_rgb(0.0, 0.25, 0.35)
    cr.rectangle(11 * s, 9 * s, 22 * s, 15 * s)
    cr.fill()
    cr.set_source_rgb(1.0, 0.65, 0.1)
    cr.arc(22 * s, 16 * s, 4 * s, 0, 6.283)
    cr.fill()

    # Power switch LED
    cr.set_source_rgb(0.9, 0.2, 0.1)
    cr.rectangle(30 * s, 33 * s, 6 * s, 4 * s)
    cr.fill()

    return Gdk.pixbuf_get_from_surface(surf, 0, 0, size, size)
