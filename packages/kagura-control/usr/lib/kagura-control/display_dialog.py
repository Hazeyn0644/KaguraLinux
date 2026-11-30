"""Windows 98 4-tab Display Properties dialog for KaguCenter."""

import os
import re
import subprocess
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gtk  # noqa: E402

from common import (
    WALLPAPER_DIRS,
    draw_appearance_preview,
    draw_crt_preview,
    launch,
    rgba_to_hex,
    run_output,
    tr,
    xfconf_get,
    xfconf_set,
)
from theme_engine import SCHEME_BY_ID, SCHEMES, apply_scheme, load_appearance_state

FIT_MODES = (
    (5, "Doldur (Zoom / Kırp)", "Zoom (Fill Screen)"),
    (4, "Ölçekle (Orantılı Sığdır)", "Scaled (Keep Aspect)"),
    (3, "Uzat (Tam Ekran)", "Stretched"),
    (2, "Döşe (Tile)", "Tiled"),
    (1, "Ortala (Centered)", "Centered"),
    (0, "Yok (Sadece Düz Renk)", "None (Solid Color Only)"),
)


def _discover_wallpapers() -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    seen: set[str] = set()
    for folder in WALLPAPER_DIRS:
        if not os.path.isdir(folder):
            continue
        for fn in sorted(os.listdir(folder)):
            if not fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                continue
            full = os.path.join(folder, fn)
            if os.path.isfile(full) and full not in seen:
                seen.add(full)
                found.append((os.path.splitext(fn)[0], full))
    return found


def _desktop_base_props() -> list[str]:
    props = [
        line.rsplit("/", 1)[0]
        for line in run_output(["xfconf-query", "-c", "xfce4-desktop", "-l"]).splitlines()
        if line.endswith("/image-style")
    ]
    return props or ["/backdrop/screen0/monitor0/workspace0"]


def _apply_desktop_bg(image_path: str | None, style_idx: int, hex_color: str) -> None:
    rgba = Gdk.RGBA()
    rgba.parse(hex_color)
    u16_r = max(0, min(65535, int(round(rgba.red * 65535))))
    u16_g = max(0, min(65535, int(round(rgba.green * 65535))))
    u16_b = max(0, min(65535, int(round(rgba.blue * 65535))))

    for base in _desktop_base_props():
        xfconf_set("xfce4-desktop", f"{base}/image-style", style_idx, "int")
        xfconf_set("xfce4-desktop", f"{base}/color-style", 0, "int")
        subprocess.run(
            [
                "xfconf-query", "-c", "xfce4-desktop", "-p", f"{base}/color1", "-n",
                "-t", "uint", "-t", "uint", "-t", "uint", "-t", "uint",
                "-s", str(u16_r), "-s", str(u16_g), "-s", str(u16_b), "-s", "65535",
            ],
            stderr=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            check=False,
        )
        if image_path and style_idx != 0:
            xfconf_set("xfce4-desktop", f"{base}/last-image", image_path, "string")


def _parse_xrandr() -> list[dict]:
    out = run_output(["xrandr", "--query"])
    outputs: list[dict] = []
    cur: dict | None = None
    for line in out.splitlines():
        m = re.match(r"^(\S+)\s+connected\b(.*)$", line)
        if m:
            cur = {"name": m.group(1), "modes": []}
            outputs.append(cur)
            continue
        if line and not line[0].isspace():
            cur = None
            continue
        if cur and line.startswith("   "):
            parts = line.strip().split()
            if not parts or "x" not in parts[0]:
                continue
            res = parts[0]
            rates: list[str] = []
            is_cur = False
            for tok in parts[1:]:
                if "*" in tok:
                    is_cur = True
                clean = tok.rstrip("*+")
                if re.match(r"^\d+(\.\d+)?$", clean):
                    rates.append(clean)
            cur["modes"].append({"mode": res, "rates": rates, "current": is_cur})
    return outputs


def show_display_dialog(parent: Gtk.Window | None, turkish: bool, selftest: bool = False) -> None:
    dlg = Gtk.Dialog(
        title="Görüntü Özellikleri (Win98)" if turkish else "Display Properties (Win98)",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(520, 500)
    if not selftest:
        dlg.add_button("İptal" if turkish else "Cancel", Gtk.ResponseType.CANCEL)
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)

    area = dlg.get_content_area()
    area.set_border_width(8)
    nb = Gtk.Notebook()
    area.pack_start(nb, True, True, 0)

    # ---------------- Tab 1: Background ----------------
    bg_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    bg_box.set_border_width(10)

    cur_style_str = xfconf_get("xfce4-desktop", f"{_desktop_base_props()[0]}/image-style", "5")
    try:
        cur_style = int(cur_style_str)
    except ValueError:
        cur_style = 5
    cur_img = xfconf_get(
        "xfce4-desktop",
        f"{_desktop_base_props()[0]}/last-image",
        "/usr/share/backgrounds/kaguralinux/kagura-clouds-default.jpg",
    )
    bg_state = {"image": cur_img if os.path.isfile(cur_img) else None, "style": cur_style, "color": "#008080"}

    crt_area = Gtk.DrawingArea()
    crt_area.set_size_request(-1, 175)
    crt_area.connect(
        "draw",
        lambda w, cr: draw_crt_preview(
            cr, w.get_allocated_width(), w.get_allocated_height(),
            bg_state["image"], bg_state["style"], bg_state["color"]
        ),
    )
    bg_box.pack_start(crt_area, False, False, 0)

    wp_store = Gtk.ListStore(str, str)
    wp_store.append(["(Yok — Klasik Düz Renk)" if turkish else "(None — Solid Color)", ""])
    for name, path in _discover_wallpapers():
        wp_store.append([name, path])

    wp_view = Gtk.TreeView(model=wp_store)
    wp_view.set_name("kagu-wp-list")
    wp_view.get_style_context().add_class("kagu-list")
    wp_view.set_headers_visible(False)
    wp_view.append_column(Gtk.TreeViewColumn("Wallpaper", Gtk.CellRendererText(), text=0))
    wp_scroll = Gtk.ScrolledWindow()
    wp_scroll.set_shadow_type(Gtk.ShadowType.IN)
    wp_scroll.set_min_content_height(120)
    wp_scroll.add(wp_view)
    bg_box.pack_start(wp_scroll, True, True, 0)

    # Pre-select current wallpaper
    for idx, row in enumerate(wp_store):
        if row[1] == (bg_state["image"] or ""):
            wp_view.get_selection().select_path(Gtk.TreePath.new_from_indices([idx]))
            break

    def on_wp_sel(sel: Gtk.TreeSelection) -> None:
        model, it = sel.get_selected()
        if not it:
            return
        p = model[it][1]
        bg_state["image"] = p or None
        if not p:
            bg_state["style"] = 0
        elif bg_state["style"] == 0:
            bg_state["style"] = 5
            fit_combo.set_active_id("5")
        crt_area.queue_draw()

    wp_view.get_selection().connect("changed", on_wp_sel)

    ctrl_grid = Gtk.Grid(column_spacing=8, row_spacing=6)
    fit_lbl = Gtk.Label(label="Görünüm Modu:" if turkish else "Picture Display:")
    fit_lbl.set_xalign(0.0)
    fit_combo = Gtk.ComboBoxText()
    for code, lbl_tr, lbl_en in FIT_MODES:
        fit_combo.append(str(code), lbl_tr if turkish else lbl_en)
    fit_combo.set_active_id(str(bg_state["style"]) if str(bg_state["style"]) in "012345" else "5")

    def on_fit_changed(cb: Gtk.ComboBoxText) -> None:
        aid = cb.get_active_id()
        if aid is not None:
            bg_state["style"] = int(aid)
            crt_area.queue_draw()

    fit_combo.connect("changed", on_fit_changed)

    col_btn = Gtk.ColorButton()
    rgba_init = Gdk.RGBA()
    rgba_init.parse(bg_state["color"])
    col_btn.set_rgba(rgba_init)

    def on_bg_color(btn: Gtk.ColorButton) -> None:
        bg_state["color"] = rgba_to_hex(btn.get_rgba())
        crt_area.queue_draw()

    col_btn.connect("color-set", on_bg_color)

    browse_btn = Gtk.Button(label="Gözat..." if turkish else "Browse...")

    def on_browse(*_) -> None:
        fc = Gtk.FileChooserDialog(
            title="Duvar Kağıdı Seç" if turkish else "Choose Wallpaper",
            parent=dlg,
            action=Gtk.FileChooserAction.OPEN,
        )
        fc.add_buttons("İptal" if turkish else "Cancel", Gtk.ResponseType.CANCEL, "Aç" if turkish else "Open", Gtk.ResponseType.OK)
        filt = Gtk.FileFilter()
        filt.set_name("Images (PNG/JPG/WEBP)")
        for pat in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
            filt.add_pattern(pat)
        fc.add_filter(filt)
        if fc.run() == Gtk.ResponseType.OK:
            chosen = fc.get_filename()
            it = wp_store.append([os.path.basename(chosen), chosen])
            wp_view.get_selection().select_iter(it)
        fc.destroy()

    browse_btn.connect("clicked", on_browse)

    apply_bg_btn = Gtk.Button(label="Arka Planı Uygula" if turkish else "Apply Background")
    apply_bg_btn.connect("clicked", lambda *_: _apply_desktop_bg(bg_state["image"], bg_state["style"], bg_state["color"]))

    ctrl_grid.attach(fit_lbl, 0, 0, 1, 1)
    ctrl_grid.attach(fit_combo, 1, 0, 1, 1)
    ctrl_grid.attach(browse_btn, 2, 0, 1, 1)
    ctrl_grid.attach(Gtk.Label(label="Düz Renk:" if turkish else "Desktop Color:", xalign=0.0), 0, 1, 1, 1)
    ctrl_grid.attach(col_btn, 1, 1, 1, 1)
    ctrl_grid.attach(apply_bg_btn, 2, 1, 1, 1)
    bg_box.pack_start(ctrl_grid, False, False, 0)
    nb.append_page(bg_box, Gtk.Label(label="Arka Plan" if turkish else "Background"))

    # ---------------- Tab 2: Appearance (Win98 Gradient + Schemes) ----------------
    app_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    app_box.set_border_width(10)
    state = load_appearance_state()
    app_state = {
        "scheme_id": state["scheme_id"],
        "gradient": bool(state["gradient"]),
        "c1": state["active_1"],
        "c2": state["active_2"],
        "font": state["title_font"],
    }

    prev_area = Gtk.DrawingArea()
    prev_area.set_size_request(-1, 170)

    def on_draw_app(w: Gtk.Widget, cr) -> None:
        sch = SCHEME_BY_ID.get(app_state["scheme_id"], SCHEMES[0])
        draw_appearance_preview(
            cr, w.get_allocated_width(), w.get_allocated_height(),
            sch, app_state["gradient"], app_state["c1"], app_state["c2"]
        )

    prev_area.connect("draw", on_draw_app)
    app_box.pack_start(prev_area, False, False, 0)

    scheme_grid = Gtk.Grid(column_spacing=8, row_spacing=8)
    scheme_combo = Gtk.ComboBoxText()
    for s in SCHEMES:
        scheme_combo.append(s["id"], s["name_tr"] if turkish else s["name_en"])
    scheme_combo.set_active_id(app_state["scheme_id"] if app_state["scheme_id"] in SCHEME_BY_ID else "win98_std")

    c1_btn = Gtk.ColorButton()
    c2_btn = Gtk.ColorButton()
    for btn, hx in ((c1_btn, app_state["c1"]), (c2_btn, app_state["c2"])):
        rg = Gdk.RGBA()
        rg.parse(hx)
        btn.set_rgba(rg)

    grad_cb = Gtk.CheckButton(
        label="Çift renkli pencere başlığı gradyanı (Windows 98)"
        if turkish
        else "Two-color titlebar gradient (Windows 98)"
    )
    grad_cb.set_active(app_state["gradient"])
    c2_btn.set_sensitive(app_state["gradient"])

    def on_scheme_changed(cb: Gtk.ComboBoxText) -> None:
        sid = cb.get_active_id()
        if not sid or sid not in SCHEME_BY_ID:
            return
        sch = SCHEME_BY_ID[sid]
        app_state["scheme_id"] = sid
        app_state["c1"] = sch["active_1"]
        app_state["c2"] = sch["active_2"]
        for btn, hx in ((c1_btn, app_state["c1"]), (c2_btn, app_state["c2"])):
            rg = Gdk.RGBA()
            rg.parse(hx)
            btn.set_rgba(rg)
        prev_area.queue_draw()

    scheme_combo.connect("changed", on_scheme_changed)

    def on_grad_toggled(cb: Gtk.CheckButton) -> None:
        app_state["gradient"] = cb.get_active()
        c2_btn.set_sensitive(app_state["gradient"])
        prev_area.queue_draw()

    grad_cb.connect("toggled", on_grad_toggled)

    def on_c1_set(btn: Gtk.ColorButton) -> None:
        app_state["c1"] = rgba_to_hex(btn.get_rgba())
        prev_area.queue_draw()

    def on_c2_set(btn: Gtk.ColorButton) -> None:
        app_state["c2"] = rgba_to_hex(btn.get_rgba())
        prev_area.queue_draw()

    c1_btn.connect("color-set", on_c1_set)
    c2_btn.connect("color-set", on_c2_set)

    font_btn = Gtk.FontButton()
    font_btn.set_font(app_state["font"])
    font_btn.connect("font-set", lambda b: app_state.__setitem__("font", b.get_font()))

    app_status = Gtk.Label(label="", xalign=0.0)
    apply_scheme_btn = Gtk.Button(label="Renk Şemasını Uygula" if turkish else "Apply Color Scheme")

    def on_apply_scheme(*_) -> None:
        ok, msg = apply_scheme(
            app_state["scheme_id"],
            gradient=app_state["gradient"],
            custom_c1=app_state["c1"],
            custom_c2=app_state["c2"],
            title_font=app_state["font"],
        )
        app_status.set_text(msg if ok else "Hata / Error")

    apply_scheme_btn.connect("clicked", on_apply_scheme)

    scheme_grid.attach(Gtk.Label(label="Renk Şeması:" if turkish else "Color Scheme:", xalign=0.0), 0, 0, 1, 1)
    scheme_grid.attach(scheme_combo, 1, 0, 3, 1)
    scheme_grid.attach(grad_cb, 0, 1, 4, 1)
    scheme_grid.attach(Gtk.Label(label="Renk 1:" if turkish else "Color 1:", xalign=0.0), 0, 2, 1, 1)
    scheme_grid.attach(c1_btn, 1, 2, 1, 1)
    scheme_grid.attach(Gtk.Label(label="Renk 2:" if turkish else "Color 2:", xalign=0.0), 2, 2, 1, 1)
    scheme_grid.attach(c2_btn, 3, 2, 1, 1)
    scheme_grid.attach(Gtk.Label(label="Başlık Yazı Tipi:" if turkish else "Title Font:", xalign=0.0), 0, 3, 1, 1)
    scheme_grid.attach(font_btn, 1, 3, 2, 1)
    scheme_grid.attach(apply_scheme_btn, 3, 3, 1, 1)
    app_box.pack_start(scheme_grid, False, False, 0)
    app_box.pack_start(app_status, False, False, 0)
    nb.append_page(app_box, Gtk.Label(label="Görünüm" if turkish else "Appearance"))

    # ---------------- Tab 3: Effects ----------------
    eff_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    eff_box.set_border_width(14)

    box_move_val = xfconf_get("xfwm4", "/general/box_move", "false").lower() == "true"
    cb_drag = Gtk.CheckButton(
        label="Pencere sürüklerken içeriği göster (kapalıysa Core 2 Duo'da daha akıcı)"
        if turkish
        else "Show window contents while dragging (uncheck for faster Core 2 Duo frame drag)"
    )
    cb_drag.set_active(not box_move_val)

    aa_val = xfconf_get("xsettings", "/Xft/Antialias", "1") != "0"
    cb_aa = Gtk.CheckButton(
        label="Ekran yazı tiplerinin kenarlarını yumuşat"
        if turkish
        else "Smooth edges of screen fonts (Antialiasing)"
    )
    cb_aa.set_active(aa_val)

    icon_sz = xfconf_get("xfce4-desktop", "/desktop-icons/icon-size", "32")
    cb_big = Gtk.CheckButton(
        label="Masaüstünde büyük simgeler kullan (48 px)"
        if turkish
        else "Use large desktop icons (48 px)"
    )
    cb_big.set_active(icon_sz == "48")

    comp_val = xfconf_get("xfwm4", "/general/use_compositing", "false").lower() == "true"
    cb_comp = Gtk.CheckButton(
        label="Pencere birleştiriciyi ve gölgeleri etkinleştir (ekstra RAM/GPU kullanır)"
        if turkish
        else "Enable window compositing & shadows (uses extra RAM/GPU)"
    )
    cb_comp.set_active(comp_val)

    def apply_effects(*_) -> None:
        xfconf_set("xfwm4", "/general/box_move", not cb_drag.get_active(), "bool")
        xfconf_set("xsettings", "/Xft/Antialias", 1 if cb_aa.get_active() else 0, "int")
        xfconf_set("xfce4-desktop", "/desktop-icons/icon-size", 48 if cb_big.get_active() else 32, "uint")
        xfconf_set("xfwm4", "/general/use_compositing", cb_comp.get_active(), "bool")

    for w in (cb_drag, cb_aa, cb_big, cb_comp):
        eff_box.pack_start(w, False, False, 0)

    eff_apply = Gtk.Button(label="Efektleri Uygula" if turkish else "Apply Effects")
    eff_apply.set_halign(Gtk.Align.START)
    eff_apply.connect("clicked", apply_effects)
    eff_box.pack_start(eff_apply, False, False, 6)
    nb.append_page(eff_box, Gtk.Label(label="Efektler" if turkish else "Effects"))

    # ---------------- Tab 4: Settings (Resolution & Monitors) ----------------
    set_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    set_box.set_border_width(14)

    outputs = _parse_xrandr()
    out_combo = Gtk.ComboBoxText()
    mode_combo = Gtk.ComboBoxText()
    rate_combo = Gtk.ComboBoxText()

    def populate_modes(*_) -> None:
        mode_combo.remove_all()
        rate_combo.remove_all()
        name = out_combo.get_active_text()
        for out in outputs:
            if out["name"] == name:
                active_mode = None
                for m in out["modes"]:
                    mode_combo.append(m["mode"], m["mode"])
                    if m["current"]:
                        active_mode = m["mode"]
                if active_mode:
                    mode_combo.set_active_id(active_mode)
                elif out["modes"]:
                    mode_combo.set_active(0)
                break

    def populate_rates(*_) -> None:
        rate_combo.remove_all()
        name = out_combo.get_active_text()
        msel = mode_combo.get_active_text()
        for out in outputs:
            if out["name"] == name:
                for m in out["modes"]:
                    if m["mode"] == msel:
                        for rt in m["rates"]:
                            rate_combo.append(rt, f"{rt} Hz")
                        if m["rates"]:
                            rate_combo.set_active(0)
                        return

    for out in outputs:
        out_combo.append_text(out["name"])
    out_combo.connect("changed", populate_modes)
    mode_combo.connect("changed", populate_rates)
    if outputs:
        out_combo.set_active(0)

    sgrid = Gtk.Grid(column_spacing=8, row_spacing=8)
    sgrid.attach(Gtk.Label(label="Ekran Çıkışı:" if turkish else "Display Output:", xalign=0.0), 0, 0, 1, 1)
    sgrid.attach(out_combo, 1, 0, 1, 1)
    sgrid.attach(Gtk.Label(label="Ekran Çözünürlüğü:" if turkish else "Screen Resolution:", xalign=0.0), 0, 1, 1, 1)
    sgrid.attach(mode_combo, 1, 1, 1, 1)
    sgrid.attach(Gtk.Label(label="Yenileme Hızı:" if turkish else "Refresh Rate:", xalign=0.0), 0, 2, 1, 1)
    sgrid.attach(rate_combo, 1, 2, 1, 1)
    set_box.pack_start(sgrid, False, False, 0)

    def apply_xrandr(*_) -> None:
        o = out_combo.get_active_text()
        m = mode_combo.get_active_text()
        r = rate_combo.get_active_id()
        if o and m:
            cmd = ["xrandr", "--output", o, "--mode", m]
            if r:
                cmd += ["--rate", r]
            subprocess.run(cmd, check=False)

    btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    res_apply = Gtk.Button(label="Çözünürlüğü Uygula" if turkish else "Apply Resolution")
    res_apply.set_sensitive(bool(outputs))
    res_apply.connect("clicked", apply_xrandr)
    adv_disp = Gtk.Button(label="Çoklu Monitör Konumlandır..." if turkish else "Multi-Monitor Layout...")
    adv_disp.connect("clicked", lambda *_: launch(["xfce4-display-settings"]))
    btn_row.pack_start(res_apply, False, False, 0)
    btn_row.pack_start(adv_disp, False, False, 0)
    set_box.pack_start(btn_row, False, False, 4)

    if not outputs:
        set_box.pack_start(
            Gtk.Label(
                label=tr(
                    "Aktif XRandR monitör çıkışı algılanmadı.",
                    "No active XRandR display output detected in this session.",
                ),
                xalign=0.0,
            ),
            False, False, 0,
        )

    nb.append_page(set_box, Gtk.Label(label="Ayarlar" if turkish else "Settings"))

    dlg.show_all()
    if selftest:
        from gi.repository import GLib
        GLib.timeout_add(350, lambda: (dlg.response(Gtk.ResponseType.OK), False)[1])

    resp = dlg.run()
    if resp == Gtk.ResponseType.OK and not selftest:
        _apply_desktop_bg(bg_state["image"], bg_state["style"], bg_state["color"])
        apply_effects()
    dlg.destroy()
