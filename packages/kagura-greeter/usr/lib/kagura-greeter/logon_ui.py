"""KaguLogon — Shared Windows 98 Welcome / Unlock dialog UI for Greeter & Lock Screen."""

import os
import subprocess
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk  # noqa: E402
import cairo  # noqa: E402

LOGON_CSS = b"""
.kagu-teal-bg {
    background-color: #008080;
}
.kagu98-win-outer {
    background-color: #c0c0c0;
    color: #000000;
    border: 1px solid #000000;
}
.kagu98-win-inner {
    background-color: #c0c0c0;
    color: #000000;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #808080;
    border-bottom: 2px solid #808080;
}
.kagu98-titlebar {
    background-image: linear-gradient(to right, #000080, #1084d0);
    color: #ffffff;
    padding: 3px 6px;
    font-weight: bold;
}
.kagu98-winbtn {
    background-color: #c0c0c0;
    color: #000000;
    padding: 0px 4px;
    min-width: 16px;
    min-height: 16px;
    font-size: 10px;
    font-weight: bold;
    border-top: 1px solid #ffffff;
    border-left: 1px solid #ffffff;
    border-right: 1px solid #404040;
    border-bottom: 1px solid #404040;
}
.kagu98-btn {
    background-color: #c0c0c0;
    color: #000000;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #404040;
    border-bottom: 2px solid #404040;
    padding: 2px 8px;
}
.kagu98-btn:active {
    border-top: 2px solid #404040;
    border-left: 2px solid #404040;
    border-right: 2px solid #ffffff;
    border-bottom: 2px solid #ffffff;
}
.kagu98-entry {
    background-color: #ffffff;
    color: #000000;
    border-top: 2px solid #808080;
    border-left: 2px solid #808080;
    border-right: 1px solid #dfdfdf;
    border-bottom: 1px solid #dfdfdf;
    padding: 2px 5px;
    min-height: 22px;
}
.kagu98-err {
    color: #a80000;
    font-size: 11px;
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


def _draw_win98_key_icon(_w: Gtk.Widget, cr: cairo.Context) -> bool:
    """Draw the iconic Windows 98 golden key + tilted 4-color security card icon."""
    # Tilted security ID card in back
    cr.save()
    cr.translate(22, 6)
    cr.rotate(0.22)
    cr.set_source_rgb(0.96, 0.96, 0.94)
    cr.rectangle(0, 0, 22, 27)
    cr.fill()
    cr.set_source_rgb(0.15, 0.15, 0.15)
    cr.set_line_width(1.5)
    cr.rectangle(0, 0, 22, 27)
    cr.stroke()
    # 4-color emblem on card
    colors = (
        (0.86, 0.18, 0.12),
        (0.22, 0.68, 0.22),
        (0.12, 0.44, 0.88),
        (0.95, 0.78, 0.10),
    )
    for idx, col in enumerate(colors):
        cr.set_source_rgb(*col)
        cr.rectangle(5 + (idx % 2) * 6, 5 + (idx // 2) * 6, 5, 5)
        cr.fill()
    cr.set_source_rgb(0.25, 0.25, 0.25)
    cr.rectangle(5, 20, 12, 2)
    cr.fill()
    cr.restore()

    # Golden key in foreground
    cr.save()
    # Key ring outline + fill
    cr.set_source_rgb(0.35, 0.24, 0.0)
    cr.arc(16, 15, 9, 0, 6.283)
    cr.fill()
    cr.set_source_rgb(1.0, 0.86, 0.14)
    cr.arc(16, 15, 7.5, 0, 6.283)
    cr.fill()
    cr.set_source_rgb(0.75, 0.75, 0.75)
    cr.arc(16, 15, 3.2, 0, 6.283)
    cr.fill()

    # Key shaft & teeth with crisp black outline
    cr.set_source_rgb(0.25, 0.18, 0.0)
    cr.rectangle(13, 22, 6, 22)
    cr.rectangle(18, 33, 6, 4)
    cr.rectangle(18, 39, 5, 4)
    cr.fill()
    cr.set_source_rgb(1.0, 0.86, 0.14)
    cr.rectangle(14, 22, 4, 21)
    cr.rectangle(18, 34, 5, 2.5)
    cr.rectangle(18, 40, 4, 2.5)
    cr.fill()
    cr.restore()
    return False


def _find_avatar(username: str) -> str | None:
    if not username:
        return None
    for path in (
        f"/var/lib/AccountsService/icons/{username}",
        os.path.expanduser(f"~{username}/.face"),
        f"/home/{username}/.face",
    ):
        if os.path.isfile(path):
            return path
    return None


class LogonWindow:
    """Fullscreen teal backdrop + centered Win98 logon/unlock dialog."""

    def __init__(
        self,
        mode: str,
        initial_user: str = "",
        on_submit=None,
        on_power=None,
        selftest: bool = False,
    ) -> None:
        self.mode = mode  # "greeter" or "lock"
        self.tr = is_turkish()
        self.on_submit = on_submit
        self.on_power = on_power
        self.selftest = selftest
        self.kbd_layout = "tr" if self.tr else "us"

        screen = Gdk.Screen.get_default()
        provider = Gtk.CssProvider()
        provider.load_from_data(LOGON_CSS)
        if screen:
            Gtk.StyleContext.add_provider_for_screen(
                screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )

        self.backdrop = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self.backdrop.set_decorated(False)
        self.backdrop.set_title("KaguLogon")
        self.backdrop.get_style_context().add_class("kagu-teal-bg")
        sw = screen.get_width() if screen else 1024
        sh = screen.get_height() if screen else 768
        self.backdrop.set_default_size(sw, sh)
        self.backdrop.move(0, 0)
        if not selftest:
            self.backdrop.fullscreen()

        def on_realize(widget: Gtk.Widget) -> None:
            win = widget.get_window()
            disp = widget.get_display()
            if win and disp:
                win.set_cursor(Gdk.Cursor.new_for_display(disp, Gdk.CursorType.LEFT_PTR))

        self.backdrop.connect("realize", on_realize)

        # Centering container
        root_overlay = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        root_overlay.set_halign(Gtk.Align.CENTER)
        root_overlay.set_valign(Gtk.Align.CENTER)
        self.backdrop.add(root_overlay)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        outer.get_style_context().add_class("kagu98-win-outer")
        outer.set_size_request(448, -1)
        root_overlay.add(outer)

        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        inner.get_style_context().add_class("kagu98-win-inner")
        outer.add(inner)

        # Titlebar
        tbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        tbar.get_style_context().add_class("kagu98-titlebar")
        if mode == "greeter":
            title_txt = "KaguraLinux'a Hoş Geldiniz" if self.tr else "Welcome to KaguraLinux"
        else:
            title_txt = "Bilgisayar Kilidini Aç" if self.tr else "Unlock Computer"
        tbar.pack_start(Gtk.Label(label=title_txt, xalign=0.0), True, True, 2)

        help_btn = Gtk.Button(label="?")
        help_btn.get_style_context().add_class("kagu98-winbtn")
        help_btn.connect("clicked", self._show_help)
        close_btn = Gtk.Button(label="X")
        close_btn.get_style_context().add_class("kagu98-winbtn")
        close_btn.connect("clicked", self._on_close_btn)
        tbar.pack_end(close_btn, False, False, 0)
        tbar.pack_end(help_btn, False, False, 0)
        inner.pack_start(tbar, False, False, 2)

        # Content row: [Key Icon + Avatar] [Prompt + Form + Error/Kbd] [OK / Cancel / Shut Down]
        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        body.set_border_width(14)
        inner.pack_start(body, True, True, 0)

        left_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        left_col.set_valign(Gtk.Align.START)
        key_area = Gtk.DrawingArea()
        key_area.set_size_request(48, 48)
        key_area.connect("draw", _draw_win98_key_icon)
        left_col.pack_start(key_area, False, False, 0)

        self.avatar_frame = Gtk.Frame()
        self.avatar_frame.set_shadow_type(Gtk.ShadowType.IN)
        self.avatar_img = Gtk.Image()
        self.avatar_frame.add(self.avatar_img)
        self.avatar_frame.set_no_show_all(True)
        left_col.pack_start(self.avatar_frame, False, False, 2)
        body.pack_start(left_col, False, False, 0)

        # Form column
        form_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        if mode == "greeter":
            prompt_txt = (
                "KaguraLinux oturumu açmak için kullanıcı adı ve parolanızı yazın."
                if self.tr
                else "Type a user name and password to log on to KaguraLinux."
            )
        else:
            prompt_txt = (
                "Bu bilgisayar kilitlendi. Kilidi açmak için parolanızı girin."
                if self.tr
                else "This computer is locked. Type your password to unlock it."
            )
        prompt_lbl = Gtk.Label(label=prompt_txt, xalign=0.0)
        prompt_lbl.set_line_wrap(True)
        prompt_lbl.set_max_width_chars(38)
        form_col.pack_start(prompt_lbl, False, False, 2)

        grid = Gtk.Grid(column_spacing=8, row_spacing=7)
        u_lbl = Gtk.Label(label="Kullanıcı adı:" if self.tr else "User name:", xalign=0.0)
        p_lbl = Gtk.Label(label="Parola:" if self.tr else "Password:", xalign=0.0)

        self.user_entry = Gtk.Entry()
        self.user_entry.get_style_context().add_class("kagu98-entry")
        self.user_entry.set_width_chars(22)
        self.user_entry.set_text(initial_user)
        if mode == "lock":
            self.user_entry.set_editable(False)
            self.user_entry.set_can_focus(False)
        else:
            self.user_entry.connect("changed", lambda *_: self._refresh_avatar())
            self.user_entry.connect("activate", lambda *_: self.pass_entry.grab_focus())

        self.pass_entry = Gtk.Entry()
        self.pass_entry.get_style_context().add_class("kagu98-entry")
        self.pass_entry.set_width_chars(22)
        self.pass_entry.set_visibility(False)
        self.pass_entry.set_invisible_char("*")
        self.pass_entry.connect("activate", lambda *_: self._trigger_submit())

        grid.attach(u_lbl, 0, 0, 1, 1)
        grid.attach(self.user_entry, 1, 0, 1, 1)
        grid.attach(p_lbl, 0, 1, 1, 1)
        grid.attach(self.pass_entry, 1, 1, 1, 1)
        form_col.pack_start(grid, False, False, 2)

        meta_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.status_lbl = Gtk.Label(label="", xalign=0.0)
        self.status_lbl.get_style_context().add_class("kagu98-err")
        meta_row.pack_start(self.status_lbl, True, True, 0)

        self.kbd_btn = Gtk.Button(label=f"[{self.kbd_layout.upper()}]")
        self.kbd_btn.get_style_context().add_class("kagu98-btn")
        self.kbd_btn.set_tooltip_text("Klavye düzenini değiştir (TR / US)" if self.tr else "Switch keyboard layout (TR / US)")
        self.kbd_btn.connect("clicked", self._toggle_kbd)
        meta_row.pack_end(self.kbd_btn, False, False, 0)
        form_col.pack_start(meta_row, False, False, 0)
        body.pack_start(form_col, True, True, 0)

        # Right button column
        btn_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        btn_col.set_valign(Gtk.Align.START)

        self.ok_btn = Gtk.Button(label="Tamam" if self.tr else "OK")
        self.ok_btn.get_style_context().add_class("kagu98-btn")
        self.ok_btn.set_size_request(86, 26)
        self.ok_btn.connect("clicked", lambda *_: self._trigger_submit())

        self.cancel_btn = Gtk.Button(label="İptal" if self.tr else "Cancel")
        self.cancel_btn.get_style_context().add_class("kagu98-btn")
        self.cancel_btn.set_size_request(86, 26)
        self.cancel_btn.connect("clicked", self._on_cancel)

        btn_col.pack_start(self.ok_btn, False, False, 0)
        btn_col.pack_start(self.cancel_btn, False, False, 0)

        if mode == "greeter":
            self.power_btn = Gtk.Button(label="Kapat..." if self.tr else "Shut Down...")
            self.power_btn.get_style_context().add_class("kagu98-btn")
            self.power_btn.set_size_request(86, 26)
            self.power_btn.connect("clicked", self._open_power_menu)
            btn_col.pack_start(self.power_btn, False, False, 6)

        body.pack_end(btn_col, False, False, 0)

        self._refresh_avatar()

    def _refresh_avatar(self) -> None:
        u = self.user_entry.get_text().strip()
        p = _find_avatar(u)
        if p:
            try:
                pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(p, 36, 36, True)
                self.avatar_img.set_from_pixbuf(pb)
                self.avatar_img.show()
                self.avatar_frame.show()
                return
            except Exception:
                pass
        self.avatar_frame.hide()

    def _toggle_kbd(self, *_) -> None:
        self.kbd_layout = "us" if self.kbd_layout == "tr" else "tr"
        subprocess.run(["setxkbmap", self.kbd_layout], stderr=subprocess.DEVNULL, check=False)
        self.kbd_btn.set_label(f"[{self.kbd_layout.upper()}]")

    def _on_cancel(self, *_) -> None:
        self.pass_entry.set_text("")
        self.status_lbl.set_text("")
        if self.mode == "greeter" and not self.user_entry.get_text().strip():
            self.user_entry.grab_focus()
        else:
            self.pass_entry.grab_focus()

    def _on_close_btn(self, *_) -> None:
        if self.mode == "greeter":
            self._open_power_menu()
        else:
            self._on_cancel()

    def _show_help(self, *_) -> None:
        dlg = Gtk.MessageDialog(
            transient_for=self.backdrop,
            flags=Gtk.DialogFlags.MODAL,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text="KaguLogon (Windows 98)",
        )
        dlg.format_secondary_text(
            "Oturum açmak için kullanıcı adınızı ve parolanızı girin.\n"
            "Canlı oturumda varsayılan giriş: kagura / live\n"
            "Sağ alttaki [TR]/[US] düğmesiyle klavye düzenini değiştirebilirsiniz."
            if self.tr
            else "Enter your Linux username and password to continue.\n"
            "Default Live ISO credentials: kagura / live\n"
            "Use the [TR]/[US] toggle to switch keyboard layout."
        )
        dlg.run()
        dlg.destroy()

    def _open_power_menu(self, *_) -> None:
        if not self.on_power:
            return
        dlg = Gtk.Dialog(
            title="KaguraLinux'u Kapat" if self.tr else "Shut Down KaguraLinux",
            transient_for=self.backdrop,
            flags=Gtk.DialogFlags.MODAL,
        )
        dlg.add_buttons("İptal" if self.tr else "Cancel", Gtk.ResponseType.CANCEL, "Tamam" if self.tr else "OK", Gtk.ResponseType.OK)
        dlg.set_default_size(320, 150)
        area = dlg.get_content_area()
        area.set_border_width(12)
        area.set_spacing(6)
        rb_off = Gtk.RadioButton.new_with_label(None, "Bilgisayarı kapat" if self.tr else "Shut down")
        rb_reb = Gtk.RadioButton.new_with_label_from_widget(rb_off, "Yeniden başlat" if self.tr else "Restart")
        rb_sus = Gtk.RadioButton.new_with_label_from_widget(rb_off, "Askıya al" if self.tr else "Suspend")
        for r in (rb_off, rb_reb, rb_sus):
            area.pack_start(r, False, False, 0)
        dlg.show_all()
        if dlg.run() == Gtk.ResponseType.OK:
            act = "shutdown"
            if rb_reb.get_active():
                act = "restart"
            elif rb_sus.get_active():
                act = "suspend"
            dlg.destroy()
            self.on_power(act)
            return
        dlg.destroy()

    def _trigger_submit(self) -> None:
        user = self.user_entry.get_text().strip()
        pw = self.pass_entry.get_text()
        if not user:
            self.set_error("Lütfen kullanıcı adını girin." if self.tr else "Please type a user name.")
            self.user_entry.grab_focus()
            return
        if self.on_submit:
            self.set_busy(True)
            self.on_submit(user, pw)

    def set_busy(self, busy: bool) -> None:
        self.ok_btn.set_sensitive(not busy)
        self.pass_entry.set_sensitive(not busy)
        if self.mode == "greeter":
            self.user_entry.set_sensitive(not busy)

    def set_error(self, msg: str) -> None:
        self.set_busy(False)
        self.status_lbl.set_text(msg)
        self.pass_entry.set_text("")
        self.pass_entry.grab_focus()

    def show(self) -> None:
        self.backdrop.show_all()
        if not self.avatar_img.get_pixbuf():
            self.avatar_frame.hide()
        if self.user_entry.get_text().strip():
            self.pass_entry.grab_focus()
        else:
            self.user_entry.grab_focus()
        if self.selftest:
            GLib.timeout_add(350, lambda: (Gtk.main_quit(), False)[1])
