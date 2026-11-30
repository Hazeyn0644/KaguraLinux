"""KaguExit — Authentic Windows 98 Dithered Shut Down Dialog for KaguraLinux."""

import getpass
import os
import subprocess
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk  # noqa: E402
import cairo  # noqa: E402

from common import apply_win98_css, draw_shutdown_pc_icon, is_turkish


def _capture_root_bg() -> GdkPixbuf.Pixbuf | None:
    try:
        root = Gdk.get_default_root_window()
        if not root:
            return None
        w, h = root.get_width(), root.get_height()
        return Gdk.pixbuf_get_from_window(root, 0, 0, w, h)
    except Exception:
        return None


def _draw_dither_backdrop(_w: Gtk.Widget, cr: cairo.Context, bg_pb: GdkPixbuf.Pixbuf | None, sw: int, sh: int) -> bool:
    if bg_pb:
        Gdk.cairo_set_source_pixbuf(cr, bg_pb, 0, 0)
        cr.paint()
    else:
        cr.set_source_rgb(0.0, 0.5, 0.5)
        cr.paint()

    # Build classic Windows 98 2x2 black/transparent checkerboard pattern
    tile = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2, 2)
    tcr = cairo.Context(tile)
    tcr.set_source_rgba(0, 0, 0, 0.72)
    tcr.rectangle(0, 0, 1, 1)
    tcr.rectangle(1, 1, 1, 1)
    tcr.fill()
    pat = cairo.SurfacePattern(tile)
    pat.set_extend(cairo.EXTEND_REPEAT)
    cr.set_source(pat)
    cr.rectangle(0, 0, sw, sh)
    cr.fill()
    return False


def _execute_power_action(action: str) -> None:
    if os.path.exists("/usr/bin/kagura-play-sound") and action in ("poweroff", "reboot", "logout"):
        subprocess.Popen(["/usr/bin/kagura-play-sound", "shutdown"], start_new_session=True)

    if action == "poweroff":
        subprocess.Popen(["systemctl", "poweroff"], start_new_session=True)
    elif action == "reboot":
        subprocess.Popen(["systemctl", "reboot"], start_new_session=True)
    elif action == "suspend":
        subprocess.Popen(["systemctl", "suspend"], start_new_session=True)
    elif action == "lock":
        for cmd in (["/usr/bin/kagura-lock"], ["light-locker-command", "-l"], ["dm-tool", "lock"], ["xflock4"]):
            if subprocess.run(["which", cmd[0]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                subprocess.Popen(cmd, start_new_session=True)
                break
    elif action == "logout":
        if os.path.exists("/usr/bin/xfce4-session-logout.xfce"):
            subprocess.Popen(["/usr/bin/xfce4-session-logout.xfce", "--logout"], start_new_session=True)
        else:
            subprocess.Popen(["loginctl", "terminate-user", getpass.getuser()], start_new_session=True)


def run_logout(selftest: bool = False) -> None:
    tr = is_turkish()
    apply_win98_css()

    bg_pb = None if selftest else _capture_root_bg()
    screen = Gdk.Screen.get_default()
    sw = screen.get_width() if screen else 1024
    sh = screen.get_height() if screen else 768

    backdrop = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
    backdrop.set_decorated(False)
    backdrop.set_app_paintable(True)
    backdrop.set_default_size(sw, sh)
    backdrop.move(0, 0)
    backdrop.connect("draw", lambda w, cr: _draw_dither_backdrop(w, cr, bg_pb, sw, sh))
    if not selftest:
        backdrop.fullscreen()

    # Centered raised Win98 modal dialog
    dlg = Gtk.Window(title="KaguraLinux'u Kapat" if tr else "Shut Down KaguraLinux")
    dlg.set_transient_for(backdrop)
    dlg.set_modal(True)
    dlg.set_decorated(False)
    dlg.set_position(Gtk.WindowPosition.CENTER_ALWAYS)
    dlg.set_default_size(390, 265)
    dlg.get_style_context().add_class("kagu98-raised")

    outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
    outer.set_border_width(3)
    dlg.add(outer)

    # Classic Win98 Gradient Titlebar
    tbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
    tbar.get_style_context().add_class("kagu98-grad-bar")
    tlbl = Gtk.Label(
        label="KaguraLinux'u Kapat" if tr else "Shut Down KaguraLinux",
        xalign=0.0,
    )
    tbar.pack_start(tlbl, True, True, 2)
    xbtn = Gtk.Button(label="X")
    xbtn.set_relief(Gtk.ReliefStyle.HALF)
    xbtn.connect("clicked", lambda *_: Gtk.main_quit())
    tbar.pack_end(xbtn, False, False, 0)
    outer.pack_start(tbar, False, False, 0)

    body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
    body.set_border_width(14)
    icon_img = Gtk.Image.new_from_pixbuf(draw_shutdown_pc_icon(44))
    icon_img.set_valign(Gtk.Align.START)
    body.pack_start(icon_img, False, False, 0)

    rbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    rbox.pack_start(
        Gtk.Label(
            label="Bilgisayarınızın ne yapmasını istiyorsunuz?" if tr else "What do you want the computer to do?",
            xalign=0.0,
        ),
        False, False, 2,
    )

    user = getpass.getuser()
    rb_off = Gtk.RadioButton.new_with_label(None, "Bilgisayarı kapat (Shut down)" if tr else "Shut down")
    rb_reb = Gtk.RadioButton.new_with_label_from_widget(rb_off, "Yeniden başlat (Restart)" if tr else "Restart")
    rb_sus = Gtk.RadioButton.new_with_label_from_widget(rb_off, "Beklemeye al (Stand by)" if tr else "Stand by (Suspend)")
    rb_lck = Gtk.RadioButton.new_with_label_from_widget(rb_off, "Ekranı kilitle (Lock screen)" if tr else "Lock screen")
    rb_log = Gtk.RadioButton.new_with_label_from_widget(rb_off, f"Oturumu kapat: {user}" if tr else f"Log off {user}...")

    for rb in (rb_off, rb_reb, rb_sus, rb_lck, rb_log):
        rbox.pack_start(rb, False, False, 0)
    body.pack_start(rbox, True, True, 0)
    outer.pack_start(body, True, True, 0)

    btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    btn_row.set_border_width(10)
    ok_btn = Gtk.Button(label="Tamam" if tr else "OK")
    ok_btn.set_size_request(88, 28)
    cancel_btn = Gtk.Button(label="İptal" if tr else "Cancel")
    cancel_btn.set_size_request(88, 28)
    cancel_btn.connect("clicked", lambda *_: Gtk.main_quit())

    def on_ok(*_) -> None:
        action = "poweroff"
        if rb_reb.get_active():
            action = "reboot"
        elif rb_sus.get_active():
            action = "suspend"
        elif rb_lck.get_active():
            action = "lock"
        elif rb_log.get_active():
            action = "logout"
        dlg.hide()
        backdrop.hide()
        if not selftest:
            _execute_power_action(action)
        Gtk.main_quit()

    ok_btn.connect("clicked", on_ok)
    btn_row.pack_end(cancel_btn, False, False, 0)
    btn_row.pack_end(ok_btn, False, False, 0)
    outer.pack_end(btn_row, False, False, 0)

    def on_key(_w: Gtk.Widget, ev: Gdk.EventKey) -> bool:
        if ev.keyval == Gdk.KEY_Escape:
            Gtk.main_quit()
            return True
        if ev.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            on_ok()
            return True
        return False

    dlg.connect("key-press-event", on_key)
    backdrop.connect("key-press-event", on_key)
    dlg.connect("destroy", Gtk.main_quit)
    backdrop.connect("destroy", Gtk.main_quit)

    backdrop.show_all()
    dlg.show_all()
    if selftest:
        GLib.timeout_add(350, lambda: (Gtk.main_quit(), False)[1])
    Gtk.main()
