"""Users & Passwords management dialog for KaguCenter (with Super User / Normal User control)."""

import getpass
import grp
import json
import os
import pwd
import subprocess
import tempfile
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, Gtk  # noqa: E402

from common import draw_retro_avatar

USER_HELPER = "/usr/lib/kagura-control/user-helper"
PRESET_AVATARS = ("pc", "key", "floppy", "cdrom", "globe", "smiley")


def _msg(parent: Gtk.Window, mtype: Gtk.MessageType, text: str) -> None:
    d = Gtk.MessageDialog(
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL,
        message_type=mtype,
        buttons=Gtk.ButtonsType.OK,
        text=text,
    )
    d.run()
    d.destroy()


def _load_avatar_pixbuf(path: str, size: int = 32) -> GdkPixbuf.Pixbuf:
    if path and os.path.isfile(path):
        try:
            return GdkPixbuf.Pixbuf.new_from_file_at_scale(path, size, size, True)
        except Exception:
            pass
    return draw_retro_avatar("pc", size)


def _pick_avatar_png(parent: Gtk.Window, turkish: bool) -> str | None:
    """Let user pick one of 6 retro pixel avatars or a custom image file; returns temp PNG path."""
    dlg = Gtk.Dialog(
        title="Profil Resmi Seç" if turkish else "Choose Profile Picture",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL,
    )
    dlg.add_button("İptal" if turkish else "Cancel", Gtk.ResponseType.CANCEL)
    dlg.set_default_size(420, 260)
    area = dlg.get_content_area()
    area.set_border_width(12)
    area.set_spacing(10)

    area.pack_start(
        Gtk.Label(
            label="Hazır retro simgelerden birini seçin veya bilgisayardan resim yükleyin:"
            if turkish
            else "Pick a retro pixel avatar or choose an image file:",
            xalign=0.0,
        ),
        False, False, 0,
    )

    chosen = {"path": None}
    grid = Gtk.Grid(column_spacing=8, row_spacing=8)
    for idx, kind in enumerate(PRESET_AVATARS):
        pb = draw_retro_avatar(kind, 56)
        btn = Gtk.Button()
        btn.set_image(Gtk.Image.new_from_pixbuf(pb))
        btn.set_tooltip_text(kind.upper())

        def on_preset(_b, p=pb) -> None:
            fd, tmp = tempfile.mkstemp(prefix="kagu-avatar-", suffix=".png")
            os.close(fd)
            p.savev(tmp, "png", [], [])
            chosen["path"] = tmp
            dlg.response(Gtk.ResponseType.OK)

        btn.connect("clicked", on_preset)
        grid.attach(btn, idx % 3, idx // 3, 1, 1)
    area.pack_start(grid, False, False, 0)

    file_btn = Gtk.Button(label="Dosyadan Resim Seç (PNG/JPG)..." if turkish else "Browse Image File (PNG/JPG)...")

    def on_file(*_) -> None:
        fc = Gtk.FileChooserDialog(
            title="Resim Seç" if turkish else "Select Image",
            parent=dlg,
            action=Gtk.FileChooserAction.OPEN,
        )
        fc.add_buttons("İptal" if turkish else "Cancel", Gtk.ResponseType.CANCEL, "Seç" if turkish else "Open", Gtk.ResponseType.OK)
        flt = Gtk.FileFilter()
        flt.set_name("Images")
        for pat in ("*.png", "*.jpg", "*.jpeg"):
            flt.add_pattern(pat)
        fc.add_filter(flt)
        if fc.run() == Gtk.ResponseType.OK:
            try:
                pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(fc.get_filename(), 96, 96, True)
                fd, tmp = tempfile.mkstemp(prefix="kagu-avatar-", suffix=".png")
                os.close(fd)
                pb.savev(tmp, "png", [], [])
                chosen["path"] = tmp
                fc.destroy()
                dlg.response(Gtk.ResponseType.OK)
                return
            except Exception as exc:
                _msg(fc, Gtk.MessageType.ERROR, str(exc))
        fc.destroy()

    file_btn.connect("clicked", on_file)
    area.pack_start(file_btn, False, False, 4)

    dlg.show_all()
    resp = dlg.run()
    dlg.destroy()
    return chosen["path"] if resp == Gtk.ResponseType.OK else None


def _run_helper(args: list[str], stdin_text: str | None = None, privileged: bool = True) -> tuple[bool, str, str]:
    cmd = (["pkexec"] if (privileged and os.geteuid() != 0) else []) + [USER_HELPER] + args
    res = subprocess.run(cmd, input=stdin_text, text=True, capture_output=True, check=False)
    return res.returncode == 0, res.stdout.strip(), res.stderr.strip()


def _local_list_users() -> list[dict]:
    ok, out, _ = _run_helper(["list"], privileged=False)
    if ok and out:
        try:
            return json.loads(out)
        except Exception:
            pass
    # Fallback pure-Python read
    admins: set[str] = set()
    try:
        admins.update(grp.getgrnam("sudo").gr_mem)
    except KeyError:
        pass
    rows = []
    for p in pwd.getpwall():
        if 1000 <= p.pw_uid < 65534:
            rows.append({
                "username": p.pw_name,
                "uid": p.pw_uid,
                "fullname": p.pw_gecos.split(",", 1)[0] or p.pw_name,
                "home": p.pw_dir,
                "is_admin": p.pw_name in admins,
                "avatar": os.path.join(p.pw_dir, ".face") if os.path.isfile(os.path.join(p.pw_dir, ".face")) else "",
            })
    return rows


def show_users_dialog(parent: Gtk.Window | None, turkish: bool, selftest: bool = False) -> None:
    dlg = Gtk.Dialog(
        title="Kullanıcılar ve Parolalar" if turkish else "Users and Passwords",
        transient_for=parent,
        flags=Gtk.DialogFlags.MODAL if parent else 0,
    )
    dlg.set_default_size(580, 470)
    dlg.add_button("Kapat" if turkish else "Close", Gtk.ResponseType.CLOSE)

    area = dlg.get_content_area()
    area.set_border_width(10)
    area.set_spacing(10)

    me = getpass.getuser()
    my_face = os.path.expanduser("~/.face")
    admins_set: set[str] = set()
    try:
        admins_set.update(grp.getgrnam("sudo").gr_mem)
    except KeyError:
        pass
    i_am_admin = (os.geteuid() == 0) or (me in admins_set)

    # Current user header
    me_frame = Gtk.Frame(label="Geçerli Kullanıcı Hesabım" if turkish else "My User Account")
    me_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    me_box.set_border_width(10)

    me_img = Gtk.Image.new_from_pixbuf(_load_avatar_pixbuf(my_face, 56))
    me_box.pack_start(me_img, False, False, 0)

    role_txt = ("Super User (Yönetici)" if turkish else "Super User (Admin)") if i_am_admin else ("Normal User" if turkish else "Normal User (Standard)")
    me_lbl = Gtk.Label()
    me_lbl.set_xalign(0.0)
    me_lbl.set_markup(f"<b>{me}</b>\n<small>{role_txt}</small>")
    me_box.pack_start(me_lbl, True, True, 0)

    def on_my_avatar(*_) -> None:
        tmp = _pick_avatar_png(dlg, turkish)
        if not tmp:
            return
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(tmp, 96, 96, True)
            pb.savev(my_face, "png", [], [])
            os.chmod(my_face, 0o644)
            # Also mirror to AccountsService if admin approves
            _run_helper(["set-avatar", me, tmp], privileged=True)
            me_img.set_from_pixbuf(_load_avatar_pixbuf(my_face, 56))
            refresh_list()
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)

    def on_my_pass(*_) -> None:
        pdlg = Gtk.Dialog(
            title="Parolamı Değiştir" if turkish else "Change My Password",
            transient_for=dlg,
            flags=Gtk.DialogFlags.MODAL,
        )
        pdlg.add_buttons("İptal" if turkish else "Cancel", Gtk.ResponseType.CANCEL, "Kaydet" if turkish else "Save", Gtk.ResponseType.OK)
        pa = pdlg.get_content_area()
        pa.set_border_width(12)
        pa.set_spacing(8)
        e_old = Gtk.Entry(visibility=False, placeholder_text="Geçerli parola" if turkish else "Current password")
        e_new1 = Gtk.Entry(visibility=False, placeholder_text="Yeni parola" if turkish else "New password")
        e_new2 = Gtk.Entry(visibility=False, placeholder_text="Yeni parola (tekrar)" if turkish else "Confirm new password")
        for w in (e_old, e_new1, e_new2):
            pa.pack_start(w, False, False, 0)
        pdlg.show_all()
        if pdlg.run() == Gtk.ResponseType.OK:
            if e_new1.get_text() != e_new2.get_text() or not e_new1.get_text():
                _msg(dlg, Gtk.MessageType.ERROR, "Parolalar eşleşmiyor veya boş." if turkish else "Passwords do not match or empty.")
            else:
                res = subprocess.run(
                    ["passwd"],
                    input=f"{e_old.get_text()}\n{e_new1.get_text()}\n{e_new2.get_text()}\n",
                    text=True,
                    capture_output=True,
                    check=False,
                )
                if res.returncode == 0:
                    _msg(dlg, Gtk.MessageType.INFO, "Parolanız güncellendi." if turkish else "Your password has been updated.")
                else:
                    _msg(dlg, Gtk.MessageType.ERROR, res.stderr.strip() or "Failed to change password.")
        pdlg.destroy()

    my_pic_btn = Gtk.Button(label="Profil Resmi..." if turkish else "Change Picture...")
    my_pic_btn.connect("clicked", on_my_avatar)
    my_pwd_btn = Gtk.Button(label="Parolam..." if turkish else "My Password...")
    my_pwd_btn.connect("clicked", on_my_pass)
    me_box.pack_end(my_pwd_btn, False, False, 0)
    me_box.pack_end(my_pic_btn, False, False, 0)
    me_frame.add(me_box)
    area.pack_start(me_frame, False, False, 0)

    # Admin Users Table
    adm_frame = Gtk.Frame(label="Sistem Kullanıcıları ve İzinler" if turkish else "System Users & Permissions")
    adm_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    adm_vbox.set_border_width(8)

    # Pixbuf, username, fullname, role_label, is_admin
    store = Gtk.ListStore(GdkPixbuf.Pixbuf, str, str, str, bool)
    tree = Gtk.TreeView(model=store)
    tree.get_style_context().add_class("kagu-tree")
    tree.append_column(Gtk.TreeViewColumn("", Gtk.CellRendererPixbuf(), pixbuf=0))
    tree.append_column(Gtk.TreeViewColumn("Kullanıcı Adı" if turkish else "Username", Gtk.CellRendererText(), text=1))
    tree.append_column(Gtk.TreeViewColumn("Tam Ad" if turkish else "Full Name", Gtk.CellRendererText(), text=2))
    tree.append_column(Gtk.TreeViewColumn("İzin Seviyesi" if turkish else "Account Type", Gtk.CellRendererText(), text=3))

    scroll = Gtk.ScrolledWindow()
    scroll.set_shadow_type(Gtk.ShadowType.IN)
    scroll.set_min_content_height(180)
    scroll.add(tree)
    adm_vbox.pack_start(scroll, True, True, 0)

    def refresh_list() -> None:
        store.clear()
        for row in _local_list_users():
            r_lbl = (
                ("Super User (Admin)" if row["is_admin"] else "Normal User")
            )
            store.append([
                _load_avatar_pixbuf(row["avatar"], 24),
                row["username"],
                row["fullname"],
                r_lbl,
                bool(row["is_admin"]),
            ])

    def selected_user() -> tuple[str, str, bool] | None:
        _, it = tree.get_selection().get_selected()
        if not it:
            return None
        return store[it][1], store[it][2], bool(store[it][4])

    btn_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)

    def on_add_user(*_) -> None:
        ad = Gtk.Dialog(
            title="Yeni Kullanıcı Ekle" if turkish else "Add New User",
            transient_for=dlg,
            flags=Gtk.DialogFlags.MODAL,
        )
        ad.add_buttons("İptal" if turkish else "Cancel", Gtk.ResponseType.CANCEL, "Oluştur" if turkish else "Create", Gtk.ResponseType.OK)
        aa = ad.get_content_area()
        aa.set_border_width(12)
        grid = Gtk.Grid(column_spacing=8, row_spacing=8)
        e_user = Gtk.Entry(placeholder_text="ör. kagura2")
        e_full = Gtk.Entry(placeholder_text="Tam Ad / Full Name")
        e_pass = Gtk.Entry(visibility=False, placeholder_text="Parola / Password")
        role_cb = Gtk.ComboBoxText()
        role_cb.append("standard", "Normal User (Standart)")
        role_cb.append("admin", "Super User (Yönetici / sudo)")
        role_cb.set_active_id("standard")
        grid.attach(Gtk.Label(label="Kullanıcı Adı:" if turkish else "Username:", xalign=0.0), 0, 0, 1, 1)
        grid.attach(e_user, 1, 0, 1, 1)
        grid.attach(Gtk.Label(label="Tam Ad:" if turkish else "Full Name:", xalign=0.0), 0, 1, 1, 1)
        grid.attach(e_full, 1, 1, 1, 1)
        grid.attach(Gtk.Label(label="Parola:" if turkish else "Password:", xalign=0.0), 0, 2, 1, 1)
        grid.attach(e_pass, 1, 2, 1, 1)
        grid.attach(Gtk.Label(label="İzin Seviyesi:" if turkish else "Role:", xalign=0.0), 0, 3, 1, 1)
        grid.attach(role_cb, 1, 3, 1, 1)
        aa.pack_start(grid, False, False, 0)
        ad.show_all()
        if ad.run() == Gtk.ResponseType.OK:
            u = e_user.get_text().strip()
            fn = e_full.get_text().strip() or u
            pw = e_pass.get_text()
            rl = role_cb.get_active_id() or "standard"
            ok, _, err = _run_helper(["add-user", u, fn, rl], stdin_text=pw + "\n", privileged=True)
            if ok:
                refresh_list()
            else:
                _msg(dlg, Gtk.MessageType.ERROR, err or "Failed to add user")
        ad.destroy()

    def on_toggle_role(*_) -> None:
        sel = selected_user()
        if not sel:
            return
        u, _, is_adm = sel
        target = "standard" if is_adm else "admin"
        ok, _, err = _run_helper(["set-role", u, target], privileged=True)
        if ok:
            refresh_list()
        else:
            _msg(dlg, Gtk.MessageType.ERROR, err or "Failed to update role")

    def on_reset_pw(*_) -> None:
        sel = selected_user()
        if not sel:
            return
        u, _, _ = sel
        pd = Gtk.Dialog(
            title=f"{u} — " + ("Parola Sıfırla" if turkish else "Reset Password"),
            transient_for=dlg,
            flags=Gtk.DialogFlags.MODAL,
        )
        pd.add_buttons("İptal" if turkish else "Cancel", Gtk.ResponseType.CANCEL, "Kaydet" if turkish else "Save", Gtk.ResponseType.OK)
        pa = pd.get_content_area()
        pa.set_border_width(12)
        e_p = Gtk.Entry(visibility=False, placeholder_text="Yeni parola" if turkish else "New password")
        pa.pack_start(e_p, False, False, 0)
        pd.show_all()
        if pd.run() == Gtk.ResponseType.OK and e_p.get_text():
            ok, _, err = _run_helper(["set-password", u], stdin_text=e_p.get_text() + "\n", privileged=True)
            if ok:
                _msg(dlg, Gtk.MessageType.INFO, "Parola güncellendi." if turkish else "Password updated.")
            else:
                _msg(dlg, Gtk.MessageType.ERROR, err or "Failed to reset password")
        pd.destroy()

    def on_set_user_pic(*_) -> None:
        sel = selected_user()
        if not sel:
            return
        u, _, _ = sel
        tmp = _pick_avatar_png(dlg, turkish)
        if not tmp:
            return
        try:
            ok, _, err = _run_helper(["set-avatar", u, tmp], privileged=True)
            if ok:
                refresh_list()
            else:
                _msg(dlg, Gtk.MessageType.ERROR, err or "Failed to set picture")
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)

    def on_del_user(*_) -> None:
        sel = selected_user()
        if not sel:
            return
        u, _, _ = sel
        cd = Gtk.MessageDialog(
            transient_for=dlg,
            flags=Gtk.DialogFlags.MODAL,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=(f"'{u}' kullanıcısı silinsin mi?" if turkish else f"Delete user '{u}'?"),
        )
        cb_rm = Gtk.CheckButton(label="Ev dizinini de sil (/home/...)" if turkish else "Also delete home directory")
        cd.get_content_area().pack_start(cb_rm, False, False, 4)
        cd.show_all()
        ans = cd.run()
        rm_home = cb_rm.get_active()
        cd.destroy()
        if ans == Gtk.ResponseType.YES:
            args = ["delete-user", u] + (["--remove-home"] if rm_home else [])
            ok, _, err = _run_helper(args, privileged=True)
            if ok:
                refresh_list()
            else:
                _msg(dlg, Gtk.MessageType.ERROR, err or "Failed to delete user")

    for label, cb in (
        ("Ekle..." if turkish else "Add...", on_add_user),
        ("Super / Normal Değiştir" if turkish else "Toggle Role", on_toggle_role),
        ("Parola..." if turkish else "Password...", on_reset_pw),
        ("Resim..." if turkish else "Picture...", on_set_user_pic),
        ("Sil" if turkish else "Delete", on_del_user),
    ):
        b = Gtk.Button(label=label)
        b.connect("clicked", cb)
        b.set_sensitive(i_am_admin)
        btn_bar.pack_start(b, False, False, 0)

    adm_vbox.pack_start(btn_bar, False, False, 0)
    if not i_am_admin:
        adm_vbox.pack_start(
            Gtk.Label(
                label=tr(
                    "Not: Diğer kullanıcıları yönetmek için Super User (sudo) yetkisi gerekir.",
                    "Note: Administrator (sudo) rights are required to manage other accounts.",
                ),
                xalign=0.0,
            ),
            False, False, 0,
        )

    adm_frame.add(adm_vbox)
    area.pack_start(adm_frame, True, True, 0)

    refresh_list()
    dlg.show_all()
    if selftest:
        from gi.repository import GLib
        GLib.timeout_add(350, lambda: (dlg.response(Gtk.ResponseType.CLOSE), False)[1])
    dlg.run()
    dlg.destroy()
