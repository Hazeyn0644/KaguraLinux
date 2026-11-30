"""KaguReg — Windows 98 regedit.exe-style xfconf Registry & Settings Editor."""

import os
import subprocess
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk  # noqa: E402

from common import BADGE_PATH, apply_win98_css, is_turkish, run_output


def _list_channels() -> list[str]:
    out = run_output(["xfconf-query", "-l"])
    chans: list[str] = []
    for line in out.splitlines():
        s = line.strip()
        if s and not s.endswith(":") and not s.startswith("/"):
            chans.append(s)
    return sorted(chans)


def _list_props(channel: str) -> dict[str, str]:
    out = run_output(["xfconf-query", "-c", channel, "-l", "-v"])
    props: dict[str, str] = {}
    for line in out.splitlines():
        parts = line.split(None, 1)
        if parts and parts[0].startswith("/"):
            props[parts[0]] = parts[1].strip() if len(parts) > 1 else ""
    return props


def _reg_type(val: str) -> str:
    low = val.lower()
    if low in ("true", "false"):
        return "REG_BOOL"
    if val.lstrip("-").isdigit():
        return "REG_DWORD"
    if val.startswith("[") and val.endswith("]"):
        return "REG_MULTI_SZ"
    return "REG_SZ"


class KaguRegWindow(Gtk.Window):
    def __init__(self) -> None:
        self.tr = is_turkish()
        super().__init__(
            title="KaguReg — Kayıt ve Ayar Düzenleyici" if self.tr else "KaguReg — Registry & Settings Editor"
        )
        self.set_default_size(760, 480)
        self.set_position(Gtk.WindowPosition.CENTER)
        if os.path.exists(BADGE_PATH):
            try:
                self.set_icon_from_file(BADGE_PATH)
            except Exception:
                pass
        apply_win98_css()

        self.cur_channel = ""
        self.cur_prefix = "/"

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)
        root.pack_start(self._build_menubar(), False, False, 0)

        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        paned.set_position(260)

        # Left tree: Computer -> HKEY_XFCE_CONFIG -> Channel -> Folder
        self.tree_store = Gtk.TreeStore(str, str, str)  # label, channel, prefix
        self.tree_view = Gtk.TreeView(model=self.tree_store)
        self.tree_view.get_style_context().add_class("kagu-tree")
        self.tree_view.set_headers_visible(False)
        self.tree_view.append_column(Gtk.TreeViewColumn("Key", Gtk.CellRendererText(), text=0))
        self.tree_view.get_selection().connect("changed", self._on_tree_changed)

        lscroll = Gtk.ScrolledWindow()
        lscroll.set_shadow_type(Gtk.ShadowType.IN)
        lscroll.add(self.tree_view)
        paned.pack1(lscroll, False, False)

        # Right table: Name | Type | Data
        self.val_store = Gtk.ListStore(str, str, str, str)  # name, reg_type, data, full_prop
        self.val_view = Gtk.TreeView(model=self.val_store)
        self.val_view.get_style_context().add_class("kagu-tree")
        self.val_view.append_column(Gtk.TreeViewColumn("Ad" if self.tr else "Name", Gtk.CellRendererText(), text=0))
        self.val_view.append_column(Gtk.TreeViewColumn("Tür" if self.tr else "Type", Gtk.CellRendererText(), text=1))
        self.val_view.append_column(Gtk.TreeViewColumn("Veri" if self.tr else "Data", Gtk.CellRendererText(), text=2))
        self.val_view.connect("row-activated", lambda *_: self._edit_selected())

        rscroll = Gtk.ScrolledWindow()
        rscroll.set_shadow_type(Gtk.ShadowType.IN)
        rscroll.add(self.val_view)
        paned.pack2(rscroll, True, False)

        root.pack_start(paned, True, True, 4)

        self.status_lbl = Gtk.Label(label="Bilgisayarım\\HKEY_XFCE_CONFIG" if self.tr else "My Computer\\HKEY_XFCE_CONFIG", xalign=0.0)
        sframe = Gtk.Frame()
        sframe.get_style_context().add_class("kagu-statusbar")
        sframe.set_shadow_type(Gtk.ShadowType.IN)
        sframe.add(self.status_lbl)
        root.pack_end(sframe, False, False, 2)

        self._populate_tree()

    def _build_menubar(self) -> Gtk.MenuBar:
        mb = Gtk.MenuBar()

        reg_mi = Gtk.MenuItem(label="Kayıt" if self.tr else "Registry")
        reg_menu = Gtk.Menu()
        ref_mi = Gtk.MenuItem(label="Yenile (F5)" if self.tr else "Refresh")
        ref_mi.connect("activate", lambda *_: self._populate_tree())
        exit_mi = Gtk.MenuItem(label="Kapat" if self.tr else "Exit")
        exit_mi.connect("activate", lambda *_: Gtk.main_quit())
        reg_menu.append(ref_mi)
        reg_menu.append(Gtk.SeparatorMenuItem())
        reg_menu.append(exit_mi)
        reg_mi.set_submenu(reg_menu)

        ed_mi = Gtk.MenuItem(label="Düzen" if self.tr else "Edit")
        ed_menu = Gtk.Menu()
        mod_mi = Gtk.MenuItem(label="Değeri Değiştir..." if self.tr else "Modify Value...")
        mod_mi.connect("activate", lambda *_: self._edit_selected())
        new_mi = Gtk.MenuItem(label="Yeni Özellik Ekle..." if self.tr else "New Property...")
        new_mi.connect("activate", lambda *_: self._new_property())
        rst_mi = Gtk.MenuItem(label="Sıfırla / Sil" if self.tr else "Reset / Delete")
        rst_mi.connect("activate", lambda *_: self._reset_selected())
        for item in (mod_mi, new_mi, rst_mi):
            ed_menu.append(item)
        ed_mi.set_submenu(ed_menu)

        mb.append(reg_mi)
        mb.append(ed_mi)
        return mb

    def _populate_tree(self) -> None:
        self.tree_store.clear()
        self.val_store.clear()
        pc_it = self.tree_store.append(None, ["Bilgisayarım (xfconf)" if self.tr else "My Computer (xfconf)", "", ""])
        root_it = self.tree_store.append(pc_it, ["HKEY_XFCE_CONFIG", "", ""])
        for ch in _list_channels():
            ch_it = self.tree_store.append(root_it, [ch, ch, "/"])
            # Collect direct subfolders for clean browsing
            prefixes: set[str] = set()
            for prop in _list_props(ch):
                parts = [p for p in prop.split("/") if p]
                if len(parts) > 1:
                    prefixes.add("/" + parts[0])
            for pref in sorted(prefixes):
                self.tree_store.append(ch_it, [pref.lstrip("/"), ch, pref])
        self.tree_view.expand_to_path(Gtk.TreePath.new_from_indices([0, 0]))

    def _on_tree_changed(self, sel: Gtk.TreeSelection) -> None:
        model, it = sel.get_selected()
        if not it:
            return
        ch, pref = model[it][1], model[it][2]
        self.cur_channel = ch
        self.cur_prefix = pref or "/"
        self.val_store.clear()
        if not ch:
            self.status_lbl.set_text("Bilgisayarım\\HKEY_XFCE_CONFIG")
            return
        self.status_lbl.set_text(f"HKEY_XFCE_CONFIG\\{ch}{pref.replace('/', chr(92))}")
        for prop, val in sorted(_list_props(ch).items()):
            if pref == "/" or prop.startswith(pref + "/") or prop == pref:
                short = prop if pref == "/" else prop[len(pref):].lstrip("/") or prop.rsplit("/", 1)[-1]
                self.val_store.append([short, _reg_type(val), val, prop])

    def _edit_selected(self) -> None:
        _, it = self.val_view.get_selection().get_selected()
        if not it or not self.cur_channel:
            return
        name, rtype, val, prop = self.val_store[it][0], self.val_store[it][1], self.val_store[it][2], self.val_store[it][3]
        dlg = Gtk.Dialog(title="Dize/Değer Düzenle" if self.tr else "Edit Value", transient_for=self, flags=Gtk.DialogFlags.MODAL)
        dlg.add_buttons("İptal" if self.tr else "Cancel", Gtk.ResponseType.CANCEL, "Tamam" if self.tr else "OK", Gtk.ResponseType.OK)
        dlg.set_default_size(380, 160)
        area = dlg.get_content_area()
        area.set_border_width(12)
        area.set_spacing(8)
        area.pack_start(Gtk.Label(label=f"{prop} ({rtype})", xalign=0.0), False, False, 0)
        entry = Gtk.Entry()
        entry.set_text(val)
        area.pack_start(entry, False, False, 0)
        dlg.show_all()
        if dlg.run() == Gtk.ResponseType.OK:
            nv = entry.get_text().strip()
            t_flag = "bool" if rtype == "REG_BOOL" else ("int" if rtype == "REG_DWORD" else "string")
            subprocess.run(["xfconf-query", "-c", self.cur_channel, "-p", prop, "-n", "-t", t_flag, "-s", nv], check=False)
            self._on_tree_changed(self.tree_view.get_selection())
        dlg.destroy()

    def _new_property(self) -> None:
        if not self.cur_channel:
            return
        dlg = Gtk.Dialog(title="Yeni Özellik" if self.tr else "New Property", transient_for=self, flags=Gtk.DialogFlags.MODAL)
        dlg.add_buttons("İptal" if self.tr else "Cancel", Gtk.ResponseType.CANCEL, "Oluştur" if self.tr else "Create", Gtk.ResponseType.OK)
        area = dlg.get_content_area()
        area.set_border_width(12)
        area.set_spacing(8)
        e_prop = Gtk.Entry(placeholder_text="/general/custom_key")
        t_cb = Gtk.ComboBoxText()
        for t in ("string", "int", "bool"):
            t_cb.append(t, t)
        t_cb.set_active_id("string")
        e_val = Gtk.Entry(placeholder_text="Değer / Value")
        for w in (e_prop, t_cb, e_val):
            area.pack_start(w, False, False, 0)
        dlg.show_all()
        if dlg.run() == Gtk.ResponseType.OK and e_prop.get_text().startswith("/"):
            subprocess.run(
                ["xfconf-query", "-c", self.cur_channel, "-p", e_prop.get_text().strip(), "-n", "-t", t_cb.get_active_id() or "string", "-s", e_val.get_text().strip()],
                check=False,
            )
            self._on_tree_changed(self.tree_view.get_selection())
        dlg.destroy()

    def _reset_selected(self) -> None:
        _, it = self.val_view.get_selection().get_selected()
        if not it or not self.cur_channel:
            return
        prop = self.val_store[it][3]
        subprocess.run(["xfconf-query", "-c", self.cur_channel, "-p", prop, "-r"], check=False)
        self._on_tree_changed(self.tree_view.get_selection())


def run_regedit(selftest: bool = False) -> None:
    win = KaguRegWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    if selftest:
        GLib.timeout_add(350, lambda: (Gtk.main_quit(), False)[1])
    Gtk.main()
