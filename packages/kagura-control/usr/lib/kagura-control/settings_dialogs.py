"""Unified KaguCenter settings dialogs replacing standalone Xfce Settings Manager windows."""

import os
import re
import subprocess
import time
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk  # noqa: E402

from common import SOUND_FLAG, launch, run_output, tr, xfconf_get, xfconf_set

AUTOSTART_DIR = os.path.expanduser("~/.config/autostart")
HELPERS_RC = os.path.expanduser("~/.config/xfce4/helpers.rc")


def _new_dialog(parent: Gtk.Window | None, title: str, w: int = 440, h: int = 320) -> Gtk.Dialog:
    dlg = Gtk.Dialog(
        title=title,
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(w, h)
    dlg.add_button("Tamam" if " Özellikleri" in title or tr("x", "y") == "x" else "OK", Gtk.ResponseType.OK)
    return dlg


def show_mouse_dialog(parent: Gtk.Window | None, turkish: bool) -> None:
    dlg = Gtk.Dialog(
        title="Fare ve Dokunmatik Yüzey" if turkish else "Mouse and Touchpad Properties",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(450, 340)
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)
    area = dlg.get_content_area()
    area.set_border_width(12)
    area.set_spacing(10)

    # Handedness
    hand_cb = Gtk.CheckButton(
        label="Sol el fare düğmesi düzeni (Birincil ve ikincil düğmeleri değiştir)"
        if turkish
        else "Left-handed button configuration (Swap primary & secondary)"
    )
    # Check xmodmap current mapping
    mmap = run_output(["xmodmap", "-pp"])
    hand_cb.set_active("1         3" in mmap)

    def on_hand_toggled(cb: Gtk.CheckButton) -> None:
        left = cb.get_active()
        subprocess.run(["xmodmap", "-e", "pointer = 3 2 1" if left else "pointer = 1 2 3"], check=False)
        for line in run_output(["xfconf-query", "-c", "pointers", "-l"]).splitlines():
            if line.endswith("/RightHanded"):
                xfconf_set("pointers", line, not left, "bool")

    hand_cb.connect("toggled", on_hand_toggled)
    area.pack_start(hand_cb, False, False, 0)

    # Pointer acceleration
    accel_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    accel_box.pack_start(Gtk.Label(label="İşaretçi Hızı:" if turkish else "Pointer Speed:", xalign=0.0), False, False, 0)
    accel_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 1.0, 10.0, 0.5)
    accel_scale.set_value(2.0)

    def on_accel(sc: Gtk.Scale) -> None:
        val = round(sc.get_value(), 1)
        for line in run_output(["xfconf-query", "-c", "pointers", "-l"]).splitlines():
            if line.endswith("/Acceleration"):
                xfconf_set("pointers", line, val, "double")

    accel_scale.connect("value-changed", on_accel)
    accel_box.pack_start(accel_scale, True, True, 0)
    area.pack_start(accel_box, False, False, 0)

    # Double click speed + interactive test area
    dc_str = xfconf_get("xsettings", "/Net/DoubleClickTime", "400")
    try:
        dc_val = int(dc_str)
    except ValueError:
        dc_val = 400
    dc_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    dc_box.pack_start(Gtk.Label(label="Çift Tıklama Süresi (ms):" if turkish else "Double-Click Time (ms):", xalign=0.0), False, False, 0)
    dc_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 150, 900, 25)
    dc_scale.set_value(dc_val)
    dc_scale.connect("value-changed", lambda s: xfconf_set("xsettings", "/Net/DoubleClickTime", int(s.get_value()), "int"))
    dc_box.pack_start(dc_scale, True, True, 0)
    area.pack_start(dc_box, False, False, 0)

    test_btn = Gtk.Button(label="Çift Tıklama Test Alanı (Buraya 2 kez tıklayın)" if turkish else "Double-Click Test Area (Click twice here)")
    last_click = {"t": 0.0, "ok": False}

    def on_test_click(*_) -> None:
        now = time.monotonic()
        limit = dc_scale.get_value() / 1000.0
        if now - last_click["t"] <= limit:
            last_click["ok"] = not last_click["ok"]
            test_btn.set_label(
                ("[ OK ] Çift tıklama algılandı!" if turkish else "[ OK ] Double-click detected!")
                if last_click["ok"]
                else ("Tekrar test etmek için çift tıklayın" if turkish else "Double-click again to test")
            )
            last_click["t"] = 0.0
        else:
            last_click["t"] = now

    test_btn.connect("clicked", on_test_click)
    area.pack_start(test_btn, False, False, 0)

    # Touchpad Tap-to-Click
    tap_cb = Gtk.CheckButton(
        label="Dokunmatik yüzeyde tıklamak için dokun (Tap-to-Click)"
        if turkish
        else "Enable Touchpad Tap-to-Click"
    )
    tap_cb.set_active(True)

    def on_tap(cb: Gtk.CheckButton) -> None:
        state = 1 if cb.get_active() else 0
        for line in run_output(["xfconf-query", "-c", "pointers", "-l"]).splitlines():
            if line.endswith("/Properties/libinput_Tapping_Enabled"):
                xfconf_set("pointers", line, state, "int")

    tap_cb.connect("toggled", on_tap)
    area.pack_start(tap_cb, False, False, 0)

    # Cursor Theme
    cur_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    cur_box.pack_start(Gtk.Label(label="İmleç Teması:" if turkish else "Cursor Theme:", xalign=0.0), False, False, 0)
    cur_combo = Gtk.ComboBoxText()
    for cid, clabel in (
        ("Chicago95_Animated_Hourglass", "Windows 95/98 Kum Saati (Varsayılan)" if turkish else "Windows 95/98 Animated Hourglass"),
        ("Chicago95_Standard", "Windows 95 Standart" if turkish else "Windows 95 Standard"),
        ("Chicago95_Emerald", "Chicago95 Zümrüt" if turkish else "Chicago95 Emerald"),
    ):
        cur_combo.append(cid, clabel)
    active_cur = xfconf_get("xsettings", "/Gtk/CursorThemeName", "Chicago95_Animated_Hourglass")
    cur_combo.set_active_id(active_cur if active_cur in ("Chicago95_Animated_Hourglass", "Chicago95_Standard", "Chicago95_Emerald") else "Chicago95_Animated_Hourglass")
    cur_combo.connect("changed", lambda cb: xfconf_set("xsettings", "/Gtk/CursorThemeName", cb.get_active_id() or "Chicago95_Animated_Hourglass"))
    cur_box.pack_start(cur_combo, True, True, 0)
    area.pack_start(cur_box, False, False, 0)

    dlg.show_all()
    dlg.run()
    dlg.destroy()


def show_keyboard_dialog(parent: Gtk.Window | None, turkish: bool) -> None:
    dlg = Gtk.Dialog(
        title="Klavye Özellikleri" if turkish else "Keyboard Properties",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(430, 310)
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)
    area = dlg.get_content_area()
    area.set_border_width(12)
    area.set_spacing(10)

    area.pack_start(Gtk.Label(label="Klavye Düzeni:" if turkish else "Keyboard Layout:", xalign=0.0), False, False, 0)
    layout_combo = Gtk.ComboBoxText()
    layouts = (
        ("tr", "Türkçe Q (tr)"),
        ("tr:f", "Türkçe F (tr -variant f)"),
        ("us", "English US (us)"),
        ("de", "Deutsch (de)"),
        ("ru", "Русский (ru)"),
    )
    for lid, llbl in layouts:
        layout_combo.append(lid, llbl)
    layout_combo.set_active_id("tr" if turkish else "us")

    def on_apply_layout(*_) -> None:
        lid = layout_combo.get_active_id() or "tr"
        if ":" in lid:
            lay, var = lid.split(":", 1)
            subprocess.run(["setxkbmap", lay, "-variant", var], check=False)
            xfconf_set("keyboard-layout", "/Default/XkbLayout", lay)
            xfconf_set("keyboard-layout", "/Default/XkbVariant", var)
        else:
            subprocess.run(["setxkbmap", lid], check=False)
            xfconf_set("keyboard-layout", "/Default/XkbLayout", lid)
            xfconf_set("keyboard-layout", "/Default/XkbVariant", "")
        xfconf_set("keyboard-layout", "/Default/XkbDisable", False, "bool")

    lrow = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    lrow.pack_start(layout_combo, True, True, 0)
    apply_lbtn = Gtk.Button(label="Düzeni Uygula" if turkish else "Apply Layout")
    apply_lbtn.connect("clicked", on_apply_layout)
    lrow.pack_start(apply_lbtn, False, False, 0)
    area.pack_start(lrow, False, False, 0)

    # Repeat delay & rate
    delay_val = int(xfconf_get("keyboards", "/Default/KeyRepeat/Delay", "500") or 500)
    rate_val = int(xfconf_get("keyboards", "/Default/KeyRepeat/Rate", "25") or 25)

    d_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    d_box.pack_start(Gtk.Label(label="Yineleme Gecikmesi (ms):" if turkish else "Repeat Delay (ms):", xalign=0.0), False, False, 0)
    d_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 200, 1000, 25)
    d_scale.set_value(delay_val)
    d_scale.connect("value-changed", lambda s: xfconf_set("keyboards", "/Default/KeyRepeat/Delay", int(s.get_value()), "int"))
    d_box.pack_start(d_scale, True, True, 0)
    area.pack_start(d_box, False, False, 0)

    r_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    r_box.pack_start(Gtk.Label(label="Yineleme Hızı (tuş/sn):" if turkish else "Repeat Rate (chars/sec):", xalign=0.0), False, False, 0)
    r_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 5, 60, 1)
    r_scale.set_value(rate_val)
    r_scale.connect("value-changed", lambda s: xfconf_set("keyboards", "/Default/KeyRepeat/Rate", int(s.get_value()), "int"))
    r_box.pack_start(r_scale, True, True, 0)
    area.pack_start(r_box, False, False, 0)

    test_entry = Gtk.Entry(placeholder_text="Tuş yinelemesini test etmek için buraya yazın..." if turkish else "Type here to test keyboard repeat rate...")
    area.pack_start(test_entry, False, False, 4)

    dlg.show_all()
    dlg.run()
    dlg.destroy()


def _sounds_enabled() -> bool:
    try:
        with open(SOUND_FLAG, "r", encoding="utf-8") as f:
            return f.read().strip() != "0"
    except OSError:
        return True


def _set_sounds_enabled(enabled: bool) -> None:
    os.makedirs(os.path.dirname(SOUND_FLAG), exist_ok=True)
    with open(SOUND_FLAG, "w", encoding="utf-8") as f:
        f.write("1\n" if enabled else "0\n")


def _get_volume_pct() -> int:
    out = run_output(["pactl", "get-sink-volume", "@DEFAULT_SINK@"])
    m = re.search(r"(\d+)%", out)
    if m:
        return min(150, int(m.group(1)))
    return 75


def show_sounds_dialog(parent: Gtk.Window | None, turkish: bool) -> None:
    dlg = Gtk.Dialog(
        title="Sesler ve Çoklu Ortam" if turkish else "Sounds and Audio Devices",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(440, 290)
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)
    area = dlg.get_content_area()
    area.set_border_width(8)
    nb = Gtk.Notebook()
    area.pack_start(nb, True, True, 0)

    # Tab 1: System chimes
    t1 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    t1.set_border_width(12)
    cb = Gtk.CheckButton(
        label="Açılış ve sistem bildirim seslerini etkinleştir (kagura-sounds)"
        if turkish
        else "Enable startup and system notification sounds (kagura-sounds)"
    )
    cb.set_active(_sounds_enabled())
    cb.connect("toggled", lambda b: _set_sounds_enabled(b.get_active()))
    t1.pack_start(cb, False, False, 0)

    grid = Gtk.Grid(column_spacing=8, row_spacing=8)
    for idx, (text, key) in enumerate((
        ("Açılış Sesi" if turkish else "Startup Sound", "startup"),
        ("Kapanış Sesi" if turkish else "Shutdown Sound", "shutdown"),
        ("Bildirim Sesi" if turkish else "Notify Sound", "notify"),
        ("Uyarı / Hata Sesi" if turkish else "Alert Sound", "error"),
    )):
        btn = Gtk.Button(label=text)
        btn.set_size_request(185, 32)
        btn.connect("clicked", lambda *_, s=key: launch(["/usr/bin/kagura-play-sound", s]))
        grid.attach(btn, idx % 2, idx // 2, 1, 1)
    t1.pack_start(grid, False, False, 0)
    nb.append_page(t1, Gtk.Label(label="Sistem Sesleri" if turkish else "System Sounds"))

    # Tab 2: Master Volume
    t2 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    t2.set_border_width(12)
    t2.pack_start(Gtk.Label(label="Ana Ses Düzeyi (%):" if turkish else "Master Output Volume (%):", xalign=0.0), False, False, 0)
    vscale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 2)
    vscale.set_value(_get_volume_pct())
    vscale.connect("value-changed", lambda s: subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{int(s.get_value())}%"], stderr=subprocess.DEVNULL, check=False))
    t2.pack_start(vscale, False, False, 0)

    mute_cb = Gtk.CheckButton(label="Sesi Kapat (Sessiz)" if turkish else "Mute Audio Output")
    mute_cb.set_active("yes" in run_output(["pactl", "get-sink-mute", "@DEFAULT_SINK@"]).lower())
    mute_cb.connect("toggled", lambda b: subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1" if b.get_active() else "0"], stderr=subprocess.DEVNULL, check=False))
    t2.pack_start(mute_cb, False, False, 0)

    pavu = Gtk.Button(label="Gelişmiş Mikser (Pavucontrol)..." if turkish else "Advanced Audio Mixer (Pavucontrol)...")
    pavu.connect("clicked", lambda *_: launch(["pavucontrol"]))
    t2.pack_start(pavu, False, False, 4)
    nb.append_page(t2, Gtk.Label(label="Ses Düzeyi" if turkish else "Volume"))

    dlg.show_all()
    dlg.run()
    dlg.destroy()


def show_power_dialog(parent: Gtk.Window | None, turkish: bool) -> None:
    dlg = Gtk.Dialog(
        title="Güç Yönetimi Seçenekleri" if turkish else "Power Management Properties",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(430, 260)
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)
    area = dlg.get_content_area()
    area.set_border_width(14)
    area.set_spacing(10)

    grid = Gtk.Grid(column_spacing=10, row_spacing=10)
    timeouts = (("0", "Hiçbir Zaman" if turkish else "Never"), ("5", "5 dk" if turkish else "5 min"), ("10", "10 dk" if turkish else "10 min"), ("15", "15 dk" if turkish else "15 min"), ("30", "30 dk" if turkish else "30 min"), ("60", "1 saat" if turkish else "1 hour"))

    disp_cb = Gtk.ComboBoxText()
    sleep_cb = Gtk.ComboBoxText()
    for cid, clbl in timeouts:
        disp_cb.append(cid, clbl)
        sleep_cb.append(cid, clbl)
    disp_cb.set_active_id(xfconf_get("xfce4-power-manager", "/xfce4-power-manager/dpms-on-ac-off", "15") or "15")
    sleep_cb.set_active_id(xfconf_get("xfce4-power-manager", "/xfce4-power-manager/inactivity-on-ac", "0") or "0")

    lid_cb = Gtk.ComboBoxText()
    for lid, llbl in (("1", "Uyku (Askıya Al)" if turkish else "Suspend"), ("3", "Ekranı Kilitle" if turkish else "Lock Screen"), ("0", "Hiçbir Şey Yapma" if turkish else "Do Nothing")):
        lid_cb.append(lid, llbl)
    lid_cb.set_active_id(xfconf_get("xfce4-power-manager", "/xfce4-power-manager/lid-action-on-ac", "1") or "1")

    grid.attach(Gtk.Label(label="Ekranı Kapat:" if turkish else "Turn Off Monitor:", xalign=0.0), 0, 0, 1, 1)
    grid.attach(disp_cb, 1, 0, 1, 1)
    grid.attach(Gtk.Label(label="Sistem Uyku Süresi:" if turkish else "System Standby:", xalign=0.0), 0, 1, 1, 1)
    grid.attach(sleep_cb, 1, 1, 1, 1)
    grid.attach(Gtk.Label(label="Dizüstü Kapak Kapatıldığında:" if turkish else "Laptop Lid Close:", xalign=0.0), 0, 2, 1, 1)
    grid.attach(lid_cb, 1, 2, 1, 1)
    area.pack_start(grid, False, False, 0)

    def apply_power(*_) -> None:
        dm = int(disp_cb.get_active_id() or 15)
        sm = int(sleep_cb.get_active_id() or 0)
        la = int(lid_cb.get_active_id() or 1)
        xfconf_set("xfce4-power-manager", "/xfce4-power-manager/dpms-enabled", dm > 0, "bool")
        xfconf_set("xfce4-power-manager", "/xfce4-power-manager/dpms-on-ac-off", dm, "uint")
        xfconf_set("xfce4-power-manager", "/xfce4-power-manager/dpms-on-battery-off", dm, "uint")
        xfconf_set("xfce4-power-manager", "/xfce4-power-manager/inactivity-on-ac", sm, "uint")
        xfconf_set("xfce4-power-manager", "/xfce4-power-manager/lid-action-on-ac", la, "uint")
        xfconf_set("xfce4-power-manager", "/xfce4-power-manager/lid-action-on-battery", la, "uint")
        if dm == 0:
            subprocess.run(["xset", "-dpms", "s", "off"], stderr=subprocess.DEVNULL, check=False)
        else:
            subprocess.run(["xset", "+dpms", "dpms", str(dm * 60), str(dm * 60), str(dm * 60)], stderr=subprocess.DEVNULL, check=False)

    apply_btn = Gtk.Button(label="Güç Ayarlarını Uygula" if turkish else "Apply Power Settings")
    apply_btn.set_halign(Gtk.Align.START)
    apply_btn.connect("clicked", apply_power)
    area.pack_start(apply_btn, False, False, 4)

    dlg.show_all()
    if dlg.run() == Gtk.ResponseType.OK:
        apply_power()
    dlg.destroy()


def show_wm_panel_dialog(parent: Gtk.Window | None, turkish: bool) -> None:
    dlg = Gtk.Dialog(
        title="Görev Çubuğu, Pencere ve Çalışma Alanları" if turkish else "Taskbar, Window Manager & Workspaces",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(450, 320)
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)
    area = dlg.get_content_area()
    area.set_border_width(14)
    area.set_spacing(10)

    grid = Gtk.Grid(column_spacing=10, row_spacing=10)

    ws_spin = Gtk.SpinButton.new_with_range(1, 8, 1)
    ws_spin.set_value(int(xfconf_get("xfwm4", "/general/workspace_count", "2") or 2))

    psize_cb = Gtk.ComboBoxText()
    for sz, lbl in (("28", "Klasik Win98 (28 px)"), ("34", "Orta (34 px)"), ("40", "Büyük (40 px)")):
        psize_cb.append(sz, lbl)
    psize_cb.set_active_id(xfconf_get("xfce4-panel", "/panels/panel-1/size", "28") or "28")

    clk_cb = Gtk.ComboBoxText()
    for fmt, lbl in (("%H:%M", "24 Saat (23:59)"), ("%H:%M:%S", "24 Saat + Saniye"), ("%I:%M %p", "12 Saat (AM/PM)")):
        clk_cb.append(fmt, lbl)
    clk_cb.set_active_id(xfconf_get("xfce4-panel", "/plugins/plugin-6/digital-time-format", "%H:%M") or "%H:%M")

    focus_cb = Gtk.ComboBoxText()
    focus_cb.append("true", "Tıklandığında odakla (Win98)" if turkish else "Click to focus (Win98)")
    focus_cb.append("false", "Fare altındaki pencereye odakla" if turkish else "Focus follows mouse")
    focus_cb.set_active_id(xfconf_get("xfwm4", "/general/click_to_focus", "true").lower())

    notif_cb = Gtk.ComboBoxText()
    for code, lbl in (("3", "Sağ Alt (Bildirim Alanı)" if turkish else "Bottom Right (System Tray)"), ("2", "Sağ Üst" if turkish else "Top Right"), ("0", "Sol Üst" if turkish else "Top Left")):
        notif_cb.append(code, lbl)
    notif_cb.set_active_id(xfconf_get("xfce4-notifyd", "/notify-location", "3") or "3")

    grid.attach(Gtk.Label(label="Çalışma Alanı Sayısı:" if turkish else "Workspace Count:", xalign=0.0), 0, 0, 1, 1)
    grid.attach(ws_spin, 1, 0, 1, 1)
    grid.attach(Gtk.Label(label="Görev Çubuğu Boyutu:" if turkish else "Taskbar Height:", xalign=0.0), 0, 1, 1, 1)
    grid.attach(psize_cb, 1, 1, 1, 1)
    grid.attach(Gtk.Label(label="Saat Biçimi:" if turkish else "Clock Format:", xalign=0.0), 0, 2, 1, 1)
    grid.attach(clk_cb, 1, 2, 1, 1)
    grid.attach(Gtk.Label(label="Pencere Odaklama:" if turkish else "Window Focus:", xalign=0.0), 0, 3, 1, 1)
    grid.attach(focus_cb, 1, 3, 1, 1)
    grid.attach(Gtk.Label(label="Bildirim Konumu:" if turkish else "Notification Corner:", xalign=0.0), 0, 4, 1, 1)
    grid.attach(notif_cb, 1, 4, 1, 1)
    area.pack_start(grid, False, False, 0)

    def apply_wm(*_) -> None:
        xfconf_set("xfwm4", "/general/workspace_count", int(ws_spin.get_value()), "int")
        xfconf_set("xfce4-panel", "/panels/panel-1/size", int(psize_cb.get_active_id() or 28), "uint")
        xfconf_set("xfce4-panel", "/plugins/plugin-6/digital-time-format", clk_cb.get_active_id() or "%H:%M")
        xfconf_set("xfwm4", "/general/click_to_focus", (focus_cb.get_active_id() or "true") == "true", "bool")
        xfconf_set("xfce4-notifyd", "/notify-location", int(notif_cb.get_active_id() or 3), "uint")

    dlg.show_all()
    if dlg.run() == Gtk.ResponseType.OK:
        apply_wm()
    dlg.destroy()


def _parse_autostart() -> list[dict]:
    items: list[dict] = []
    if not os.path.isdir(AUTOSTART_DIR):
        return items
    for fn in sorted(os.listdir(AUTOSTART_DIR)):
        if not fn.endswith(".desktop"):
            continue
        p = os.path.join(AUTOSTART_DIR, fn)
        name, exe, hidden = fn, "", False
        try:
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("Name="):
                        name = line.split("=", 1)[1].strip()
                    elif line.startswith("Exec="):
                        exe = line.split("=", 1)[1].strip()
                    elif line.startswith("Hidden="):
                        hidden = line.split("=", 1)[1].strip().lower() == "true"
        except OSError:
            continue
        items.append({"file": p, "name": name, "exec": exe, "enabled": not hidden})
    return items


def show_startup_defaults_dialog(parent: Gtk.Window | None, turkish: bool) -> None:
    dlg = Gtk.Dialog(
        title="Başlangıç ve Öntanımlı Uygulamalar" if turkish else "Startup & Default Programs",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(500, 360)
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)
    area = dlg.get_content_area()
    area.set_border_width(8)
    nb = Gtk.Notebook()
    area.pack_start(nb, True, True, 0)

    # Tab 1: Autostart
    t1 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    t1.set_border_width(10)
    store = Gtk.ListStore(bool, str, str, str)

    def reload_auto() -> None:
        store.clear()
        for it in _parse_autostart():
            store.append([it["enabled"], it["name"], it["exec"], it["file"]])

    reload_auto()
    tree = Gtk.TreeView(model=store)
    rt = Gtk.CellRendererToggle()

    def on_toggle(_cell, path_str: str) -> None:
        it = store.get_iter(path_str)
        new_val = not store[it][0]
        store[it][0] = new_val
        fpath = store[it][3]
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                lines = f.read().splitlines()
            lines = [ln for ln in lines if not ln.startswith("Hidden=")]
            lines.append(f"Hidden={'false' if new_val else 'true'}")
            with open(fpath, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except OSError:
            pass

    rt.connect("toggled", on_toggle)
    tree.append_column(Gtk.TreeViewColumn("Aktif" if turkish else "On", rt, active=0))
    tree.append_column(Gtk.TreeViewColumn("Uygulama" if turkish else "Program", Gtk.CellRendererText(), text=1))
    tree.append_column(Gtk.TreeViewColumn("Komut" if turkish else "Command", Gtk.CellRendererText(), text=2))

    sc = Gtk.ScrolledWindow()
    sc.set_shadow_type(Gtk.ShadowType.IN)
    sc.set_min_content_height(180)
    sc.add(tree)
    t1.pack_start(sc, True, True, 0)

    def on_add_auto(*_) -> None:
        ad = Gtk.Dialog(title="Başlangıç Programı Ekle" if turkish else "Add Startup Item", transient_for=dlg, flags=Gtk.DialogFlags.MODAL)
        ad.add_buttons("İptal" if turkish else "Cancel", Gtk.ResponseType.CANCEL, "Ekle" if turkish else "Add", Gtk.ResponseType.OK)
        aa = ad.get_content_area()
        aa.set_border_width(12)
        aa.set_spacing(8)
        e_n = Gtk.Entry(placeholder_text="Ad (ör. KaguDesk)")
        e_c = Gtk.Entry(placeholder_text="Komut (ör. /usr/bin/kagudesk)")
        aa.pack_start(e_n, False, False, 0)
        aa.pack_start(e_c, False, False, 0)
        ad.show_all()
        if ad.run() == Gtk.ResponseType.OK and e_n.get_text().strip() and e_c.get_text().strip():
            os.makedirs(AUTOSTART_DIR, exist_ok=True)
            safe = re.sub(r"[^a-zA-Z0-9_-]+", "-", e_n.get_text().strip()).lower()
            with open(os.path.join(AUTOSTART_DIR, f"{safe}.desktop"), "w", encoding="utf-8") as f:
                f.write(f"[Desktop Entry]\nType=Application\nName={e_n.get_text().strip()}\nExec={e_c.get_text().strip()}\nHidden=false\n")
            reload_auto()
        ad.destroy()

    add_btn = Gtk.Button(label="+ Başlangıç Öğesi Ekle" if turkish else "+ Add Startup Program")
    add_btn.set_halign(Gtk.Align.START)
    add_btn.connect("clicked", on_add_auto)
    t1.pack_start(add_btn, False, False, 0)
    nb.append_page(t1, Gtk.Label(label="Başlangıç" if turkish else "Startup"))

    # Tab 2: Default Applications
    t2 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    t2.set_border_width(12)
    dgrid = Gtk.Grid(column_spacing=10, row_spacing=10)

    wb_cb = Gtk.ComboBoxText()
    wb_cb.append("firefox-esr", "Firefox ESR (Kagura Y2K)")
    wb_cb.append("chromium", "Chromium")
    wb_cb.set_active_id("firefox-esr")

    fm_cb = Gtk.ComboBoxText()
    fm_cb.append("Thunar", "Thunar (Klasik Gezgin)")
    fm_cb.set_active_id("Thunar")

    term_cb = Gtk.ComboBoxText()
    term_cb.append("xfce4-terminal", "Xfce Terminal (Klasik DOS)")
    term_cb.set_active_id("xfce4-terminal")

    dgrid.attach(Gtk.Label(label="Web Tarayıcısı:" if turkish else "Web Browser:", xalign=0.0), 0, 0, 1, 1)
    dgrid.attach(wb_cb, 1, 0, 1, 1)
    dgrid.attach(Gtk.Label(label="Dosya Yöneticisi:" if turkish else "File Manager:", xalign=0.0), 0, 1, 1, 1)
    dgrid.attach(fm_cb, 1, 1, 1, 1)
    dgrid.attach(Gtk.Label(label="Uçbirim Öykünücüsü:" if turkish else "Terminal Emulator:", xalign=0.0), 0, 2, 1, 1)
    dgrid.attach(term_cb, 1, 2, 1, 1)
    t2.pack_start(dgrid, False, False, 0)

    def apply_defaults(*_) -> None:
        os.makedirs(os.path.dirname(HELPERS_RC), exist_ok=True)
        wb = wb_cb.get_active_id() or "firefox-esr"
        fm = fm_cb.get_active_id() or "Thunar"
        tm = term_cb.get_active_id() or "xfce4-terminal"
        with open(HELPERS_RC, "w", encoding="utf-8") as f:
            f.write(f"WebBrowser={wb}\nFileManager={fm}\nTerminalEmulator={tm}\n")
        subprocess.run(["xdg-mime", "default", f"{wb}.desktop", "x-scheme-handler/http", "x-scheme-handler/https"], stderr=subprocess.DEVNULL, check=False)

    app_def_btn = Gtk.Button(label="Varsayılanları Kaydet" if turkish else "Save Defaults")
    app_def_btn.set_halign(Gtk.Align.START)
    app_def_btn.connect("clicked", apply_defaults)
    t2.pack_start(app_def_btn, False, False, 4)
    nb.append_page(t2, Gtk.Label(label="Öntanımlı Uygulamalar" if turkish else "Default Programs"))

    dlg.show_all()
    dlg.run()
    dlg.destroy()


def show_a11y_drives_dialog(parent: Gtk.Window | None, turkish: bool) -> None:
    dlg = Gtk.Dialog(
        title="Erişilebilirlik ve Çıkarılabilir Sürücüler" if turkish else "Accessibility & Removable Drives",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(450, 280)
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)
    area = dlg.get_content_area()
    area.set_border_width(14)
    area.set_spacing(10)

    sticky_cb = Gtk.CheckButton(label="Yapışkan Tuşları Etkinleştir (Shift/Ctrl tek parmak)" if turkish else "Enable Sticky Keys")
    sticky_cb.set_active(xfconf_get("accessibility", "/StickyKeys", "false").lower() == "true")

    dpi_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    dpi_box.pack_start(Gtk.Label(label="Ekran Yazı Ölçeği (DPI):" if turkish else "Display Text Scale (DPI):", xalign=0.0), False, False, 0)
    dpi_cb = Gtk.ComboBoxText()
    for val, lbl in (("96", "100% (96 DPI — Klasik)"), ("120", "125% (120 DPI)"), ("144", "150% (144 DPI — HiDPI)")):
        dpi_cb.append(val, lbl)
    dpi_cb.set_active_id(xfconf_get("xsettings", "/Xft/DPI", "96") or "96")
    dpi_box.pack_start(dpi_cb, True, True, 0)

    usb_mount_cb = Gtk.CheckButton(label="USB bellek ve diskleri takıldığında otomatik bağla" if turkish else "Auto-mount removable USB drives when connected")
    usb_mount_cb.set_active(xfconf_get("thunar-volman", "/automount-drives/enabled", "true").lower() == "true")

    usb_open_cb = Gtk.CheckButton(label="Bağlanan sürücüleri Dosya Gezgininde otomatik aç" if turkish else "Automatically browse removable drives when mounted")
    usb_open_cb.set_active(xfconf_get("thunar-volman", "/autobrowse/enabled", "true").lower() == "true")

    for w in (sticky_cb, dpi_box, usb_mount_cb, usb_open_cb):
        area.pack_start(w, False, False, 0)

    def apply_a11y(*_) -> None:
        xfconf_set("accessibility", "/StickyKeys", sticky_cb.get_active(), "bool")
        xfconf_set("xsettings", "/Xft/DPI", int(dpi_cb.get_active_id() or 96), "int")
        xfconf_set("thunar-volman", "/automount-drives/enabled", usb_mount_cb.get_active(), "bool")
        xfconf_set("thunar-volman", "/automount-media/enabled", usb_mount_cb.get_active(), "bool")
        xfconf_set("thunar-volman", "/autobrowse/enabled", usb_open_cb.get_active(), "bool")

    dlg.show_all()
    if dlg.run() == Gtk.ResponseType.OK:
        apply_a11y()
    dlg.destroy()


def show_perf_dialog(parent: Gtk.Window | None, turkish: bool) -> None:
    dlg = Gtk.Dialog(
        title="Performans ve KaguTurbo Motoru" if turkish else "Performance & KaguTurbo Engine",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.add_button("Tamam" if turkish else "OK", Gtk.ResponseType.OK)
    dlg.set_default_size(470, 300)
    area = dlg.get_content_area()
    area.set_spacing(10)
    area.set_border_width(12)

    swap_txt = ""
    try:
        with open("/proc/swaps", "r", encoding="utf-8") as fh:
            swap_txt = fh.read()
    except OSError:
        pass
    zram = ("Aktif" if turkish else "Active") if "zram" in swap_txt else ("Pasif" if turkish else "Inactive")
    earlyoom = run_output(["systemctl", "is-active", "earlyoom"]) or ("bilinmiyor" if turkish else "unknown")
    icon_cache_ok = os.path.isfile("/usr/share/icons/Chicago95/icon-theme.cache")
    cache_lbl = (
        ("Hazır (Hızlı mmap)" if turkish else "Ready (Fast mmap)")
        if icon_cache_ok
        else ("Eksik — Onar Önerilir" if turkish else "Missing — Repair Recommended")
    )
    virt_raw = run_output(["systemd-detect-virt", "-v"]) or "physical"
    virt_lbl = (
        f"Sanal Makine ({virt_raw})" if turkish else f"Virtual Machine ({virt_raw})"
    ) if virt_raw not in ("none", "physical") else ("Fiziksel Donanım" if turkish else "Physical Hardware")

    info = Gtk.Label(xalign=0.0)
    info.set_line_wrap(True)
    info.set_markup(
        f"<b>KaguTurbo İkon Önbelleği:</b> {cache_lbl}\n"
        f"<b>zram Swap:</b> {zram}   •   <b>earlyoom:</b> {earlyoom}\n"
        f"<b>Donanım Ortamı:</b> {virt_lbl}\n\n"
        + (
            "Düşük RAM (&lt;450 MB) ve Core 2 Duo akıcılığı için pencere birleştirici varsayılan olarak kapalıdır."
            if turkish
            else "Window compositing is disabled by default for &lt;450 MB idle RAM and Core 2 Duo speed."
        )
    )
    area.pack_start(info, False, False, 0)

    comp_cb = Gtk.CheckButton(
        label="Xfce Pencere Birleştiriciyi (Compositing / Gölge) Etkinleştir"
        if turkish
        else "Enable Xfce Window Compositing (Shadows / Transparency)"
    )
    comp_cb.set_active(xfconf_get("xfwm4", "/general/use_compositing", "false").lower() == "true")

    def on_comp(btn: Gtk.CheckButton) -> None:
        xfconf_set("xfwm4", "/general/show_popup_shadow", False, "bool")
        xfconf_set("xfwm4", "/general/use_compositing", btn.get_active(), "bool")
        launch(["xfce4-panel", "-r"])

    comp_cb.connect("toggled", on_comp)
    area.pack_start(comp_cb, False, False, 2)

    turbo_btn = Gtk.Button(
        label="⚡ KaguTurbo Önbellek, D-Bus & VM Hızlandırmasını Şimdi Uygula"
        if turkish
        else "⚡ Apply KaguTurbo Icon Cache, D-Bus & VM Optimization"
    )
    turbo_status = Gtk.Label(xalign=0.0)
    turbo_status.set_text("")

    def on_turbo(_btn: Gtk.Button) -> None:
        if os.path.exists("/usr/lib/kaguralinux/kaguturbo-apply"):
            res = subprocess.run(["pkexec", "/usr/lib/kaguralinux/kaguturbo-apply"], check=False)
            turbo_status.set_text(
                ("KaguTurbo optimizasyonları uygulandı! İkon önbelleği güncellendi."
                 if turkish else "KaguTurbo optimizations applied cleanly!")
                if res.returncode == 0
                else ("Yetki iptal edildi veya hata oluştu." if turkish else "Authorization cancelled or failed.")
            )

    turbo_btn.connect("clicked", on_turbo)
    area.pack_start(turbo_btn, False, False, 2)
    area.pack_start(turbo_status, False, False, 0)

    optin_path = os.path.expanduser("~/.config/kaguralinux/telemetry_optin")
    optin_cb = Gtk.CheckButton(
        label="Anonim aktif kurulum sayacına katıl (isteğe bağlı, kişisel veri yok)"
        if turkish
        else "Join anonymous active installation counter (optional, zero personal data)"
    )
    try:
        with open(optin_path, "r", encoding="utf-8") as f:
            optin_cb.set_active(f.read().strip() == "1")
    except OSError:
        optin_cb.set_active(False)

    def on_tel(btn: Gtk.CheckButton) -> None:
        os.makedirs(os.path.dirname(optin_path), exist_ok=True)
        if btn.get_active():
            with open(optin_path, "w", encoding="utf-8") as f:
                f.write("1\n")
            launch(["/usr/bin/kagura-active-ping"])
        elif os.path.exists(optin_path):
            os.remove(optin_path)

    optin_cb.connect("toggled", on_tel)
    area.pack_start(optin_cb, False, False, 2)

    dlg.show_all()
    dlg.run()
    dlg.destroy()
