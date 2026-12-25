#!/usr/bin/python3 -I
"""GPU Switch window. Reads status itself; every change goes through the helper."""
import json
import os
import subprocess
import sys
import threading

sys.path.insert(0, "/usr/lib/gpu-switch")
import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango  # noqa: E402
import gs_core as core  # noqa: E402
from gs_core import LINUX, WINDOWS  # noqa: E402
from gs_text import LANG_NAMES, LANGS, Text  # noqa: E402

APP_ID = "io.github.osamaamin2011.GpuSwitch"
AUTHOR = "Osama Amin"
PAGE = "https://github.com/osamaamin2011/gpu-switch"
HELPER = "/usr/lib/gpu-switch/gpu-switch-helper"


t = Text()

CSS = """
.gs-hero { padding: 6px 12px 2px 12px; }
.gs-dot { min-width: 10px; min-height: 10px; border-radius: 5px; }
.gs-dot.ok { background: @success_color; }
.gs-dot.wait { background: @warning_color; }
.gs-dot.bad { background: @error_color; }
.gs-mode { padding: 18px 16px; border-radius: 14px; }
.gs-mode:checked { background: alpha(@accent_bg_color, .16); box-shadow: inset 0 0 0 2px @accent_bg_color; }
.gs-tag { font-size: .82em; font-weight: 700; padding: 2px 9px; border-radius: 99px;
          background: alpha(@success_color, .18); color: @success_color; }
.gs-tag.next { background: alpha(@warning_color, .2); color: @warning_color; }
"""


def winboat(*args):
    r = core.run(["/usr/bin/python3", "-I", "/usr/lib/gpu-switch/gs_winboat.py", *args], 90)
    return json.loads(r.stdout.strip().splitlines()[-1])


def winboat_info():
    try:
        return winboat("info")
    except Exception:
        return {"installed": False, "running": False, "gpu": False, "autostart": False, "error": "unknown"}


def label(text, *classes, **kw):
    w = Gtk.Label(label=text, wrap=True, xalign=0, wrap_mode=Pango.WrapMode.WORD_CHAR, **kw)
    for c in classes:
        w.add_css_class(c)
    return w


class ModeCard(Gtk.ToggleButton):
    def __init__(self, icon, title, text):
        super().__init__(hexpand=True)
        self.add_css_class("card")
        self.add_css_class("gs-mode")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        top = Gtk.Box(spacing=8)
        top.append(Gtk.Image(icon_name=icon, pixel_size=32, hexpand=True, halign=Gtk.Align.START))
        self.tag = Gtk.Label(valign=Gtk.Align.START, visible=False)
        self.tag.add_css_class("gs-tag")
        top.append(self.tag)
        box.append(top)
        box.append(label(title, "title-3"))
        box.append(label(text, "dim-label", width_chars=20, max_width_chars=26))
        self.set_child(box)
        self.update_property([Gtk.AccessibleProperty.LABEL], [title])

    def set_tag(self, text, following=False):
        self.tag.set_visible(bool(text))
        self.tag.set_label(text or "")
        (self.tag.add_css_class if following else self.tag.remove_css_class)("next")


class Progress(Adw.Dialog):
    """Runs the helper and shows each step as it happens."""

    def __init__(self, win, args, title, on_success):
        super().__init__(title=title, content_width=440, can_close=False)
        self.win, self.on_success = win, on_success
        self.error, self.finished, self.rows, self.stderr = None, False, [], ""
        self.view = Adw.ToolbarView()
        self.view.add_top_bar(Adw.HeaderBar(show_start_title_buttons=False, show_end_title_buttons=False))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                      margin_top=6, margin_bottom=24, margin_start=20, margin_end=20)
        self.note = label(t("p_password"), "dim-label")
        box.append(self.note)
        self.list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, visible=False)
        self.list.add_css_class("boxed-list")
        box.append(self.list)
        self.view.set_content(box)
        self.set_child(self.view)
        self.present(win)
        try:
            self.proc = Gio.Subprocess.new(["pkexec", HELPER, *args],
                                           Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_SILENCE)
        except GLib.Error as e:
            self.error = {"error": "unexpected", "detail": e.message}
            GLib.idle_add(self.close_with_error)
            return
        self.stream = Gio.DataInputStream.new(self.proc.get_stdout_pipe())
        self.read_next()

    def read_next(self):
        self.stream.read_line_async(GLib.PRIORITY_DEFAULT, None, self.on_line)

    def on_line(self, stream, res):
        line, _n = stream.read_line_finish_utf8(res)
        if line is None:
            self.proc.wait_async(None, self.on_exit)
            return
        try:
            msg = json.loads(line)
        except ValueError:
            msg = {}
        if "step" in msg:
            self.add_step(msg["step"])
        if "error" in msg:
            self.error = msg
        if msg.get("done"):
            self.finished = True
            self.mark_last("object-select-symbolic", "success")
        self.read_next()

    def mark_last(self, icon, css):
        if self.rows:
            row, spinner = self.rows[-1]
            if spinner:
                row.remove(spinner)
                image = Gtk.Image(icon_name=icon)
                image.add_css_class(css)
                row.add_suffix(image)
                self.rows[-1] = (row, None)

    def add_step(self, key):
        if key == "rollback":
            self.mark_last("dialog-error-symbolic", "error")
        else:
            self.mark_last("object-select-symbolic", "success")
        self.note.set_label(t("p_wait"))
        self.list.set_visible(True)
        row = Adw.ActionRow(title=t("s_" + key))
        spinner = Gtk.Spinner(spinning=True)
        row.add_suffix(spinner)
        self.list.append(row)
        self.rows.append((row, spinner))

    def on_exit(self, proc, res):
        proc.wait_finish(res)
        code = proc.get_exit_status() if proc.get_if_exited() else -1
        if self.finished and code == 0:
            self.force_close()
            self.on_success()
        elif self.error is None and not self.rows and code in (126, 127):
            self.force_close()  # password dialog dismissed: nothing happened
            self.win.toast(t("cancelled"))
            self.win.refresh()
        else:
            self.error = self.error or {"error": "unexpected", "detail": "exit %s" % code}
            self.close_with_error()

    def close_with_error(self):
        self.force_close()
        self.win.show_error(self.error["error"], self.error.get("detail", ""))
        self.win.refresh()


class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=t("app"), default_width=620, default_height=810)
        self.set_size_request(360, 480)
        self.status, self.winboat, self.refreshing, self.saving = None, None, False, False

        menu, tail, langs = Gio.Menu(), Gio.Menu(), Gio.Menu()
        for key in ("refresh", "log", "report", "restore"):
            menu.append(t("m_" + key), "win." + key)
        langs.append(t("m_auto"), "win.language::auto")
        for code in LANGS:
            langs.append(LANG_NAMES[code], "win.language::" + code)
        tail.append_submenu(t("m_language"), langs)
        tail.append(t("m_about"), "win.about")
        menu.append_section(None, tail)
        for name, fn in (("refresh", self.refresh), ("log", self.open_log), ("report", self.copy_report),
                         ("restore", self.ask_restore), ("about", self.about)):
            a = Gio.SimpleAction(name=name)
            a.connect("activate", lambda _a, _p, f=fn: f())
            self.add_action(a)
        lang = Gio.SimpleAction.new_stateful("language", GLib.VariantType("s"), GLib.Variant("s", t.choice))
        lang.connect("activate", lambda _a, p: app.set_language(p.get_string()))
        self.add_action(lang)
        head = Adw.HeaderBar()
        head.pack_end(Gtk.MenuButton(icon_name="open-menu-symbolic", menu_model=menu, tooltip_text=t("menu")))

        self.banner = Adw.Banner(button_label=t("restart"))
        self.banner.connect("button-clicked", lambda *_: self.reboot())

        self.dot = Gtk.Box(valign=Gtk.Align.CENTER)
        self.dot.add_css_class("gs-dot")
        self.hero = label(t("checking"), "title-1")
        self.sub = label("", "dim-label")
        line = Gtk.Box(spacing=12)
        line.append(self.dot)
        line.append(self.hero)
        hero = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        hero.add_css_class("gs-hero")
        hero.append(line)
        hero.append(self.sub)

        self.cards = {m: ModeCard("gpu-switch-%s-symbolic" % m, t(m), t("card_" + m)) for m in (LINUX, WINDOWS)}
        self.cards[WINDOWS].set_group(self.cards[LINUX])
        modes = Gtk.Box(spacing=12, homogeneous=True)
        for card in self.cards.values():
            card.connect("toggled", lambda *_: self.sync_button())
            modes.append(card)

        self.button = Gtk.Button(halign=Gtk.Align.CENTER, sensitive=False)
        self.button.add_css_class("pill")
        self.button.add_css_class("suggested-action")
        self.button.connect("clicked", lambda *_: self.ask_switch())

        group = Adw.PreferencesGroup(title=t("details"))
        self.rows = {}
        for key, title in (("gpu", t("d_gpu")), ("driver", t("d_driver")),
                           ("winboat", "WinBoat"), ("display", t("d_display"))):
            row = Adw.ActionRow(title=title, subtitle="…")
            row.add_css_class("property")
            group.add(row)
            self.rows[key] = row

        self.auto = Adw.SwitchRow(title=t("auto"), subtitle=t("auto_sub"))
        self.auto_id = self.auto.connect("notify::active", lambda *_: self.set_autostart())
        self.auto_group = Adw.PreferencesGroup(title="WinBoat", visible=False)
        self.auto_group.add(self.auto)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=22,
                      margin_top=18, margin_bottom=28, margin_start=18, margin_end=18)
        for w in (hero, modes, self.button, self.auto_group, group):
            box.append(w)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True,
                                    child=Adw.Clamp(child=box, maximum_size=600))
        self.toasts = Adw.ToastOverlay(child=scroll)
        view = Adw.ToolbarView(content=self.toasts)
        view.add_top_bar(head)
        view.add_top_bar(self.banner)
        self.set_content(view)
        self.connect("notify::is-active", lambda *_: self.is_active() and self.refresh())
        self.refresh()

    def toast(self, text):
        self.toasts.add_toast(Adw.Toast(title=text))

    # -- status ---------------------------------------------------------------
    def refresh(self):
        if self.refreshing:
            return
        self.refreshing = True

        def work():
            data = core.status(), winboat_info()
            GLib.idle_add(self.show_status, *data)
        threading.Thread(target=work, daemon=True).start()

    def show_status(self, s, wb):
        first = self.status is None
        changed = first or s["configured"] != self.status["configured"]
        self.refreshing, self.status, self.winboat = False, s, wb
        gpu = s["gpu"]
        for c in ("ok", "wait", "bad"):
            self.dot.remove_css_class(c)
        if not gpu:
            tone, title, sub = "bad", t("no_card"), t("no_card_sub")
        elif s["healthy"]:
            tone, title, sub = "ok", t("with", s["actual"]), t("ready_" + s["actual"])
        else:
            tone, title, sub = "bad", t("not_ready"), t("not_ready_sub", s["booted"])
        if s["pending"] and gpu:
            tone, sub = "wait", t("after_restart", s["configured"])
        self.dot.add_css_class(tone)
        self.hero.set_label(title)
        self.sub.set_label(sub)
        self.banner.set_title(t("banner", s["configured"]))
        self.banner.set_revealed(s["pending"])
        for mode, card in self.cards.items():
            if s["pending"] and mode == s["configured"]:
                card.set_tag(t("tag_next"), True)
            else:
                card.set_tag(t("tag_now") if gpu and mode == s["actual"] else None)
        if changed:
            self.cards[s["configured"]].set_active(True)

        self.rows["gpu"].set_subtitle(GLib.markup_escape_text(t.latin(gpu["name"])) if gpu else t("missing"))
        if not gpu:
            text = t("missing")
        elif gpu["driver"] == "vfio-pci":
            text = t("reserved") + " " + t.latin("(vfio-pci)")
        else:
            text = t.latin(gpu["driver"]) if gpu["driver"] else t("none")
        self.rows["driver"].set_subtitle(text)
        if not wb["installed"]:
            text = t("wb_none")
        elif wb["error"]:
            text = t({"docker": "wb_docker", "runtime": "wb_runtime"}.get(wb["error"], "wb_unknown"))
        else:
            text = t("wb_running" if wb["running"] else "wb_stopped") + t("sep") + t("wb_gpu" if wb["gpu"] else "wb_nogpu")
        self.rows["winboat"].set_subtitle(text)
        self.auto_group.set_visible(wb["installed"] and not wb["error"])
        if not self.saving:
            self.show_autostart(wb["autostart"])
        if s["nvidia_displays"]:
            text = t("disp_on") + " " + t.latin("(" + ", ".join(s["nvidia_displays"]) + ")")
        else:
            text = t("disp_free" if s["actual"] == LINUX else "disp_off")
        self.rows["display"].set_subtitle(text)
        self.sync_button()
        return False

    def selected(self):
        return LINUX if self.cards[LINUX].get_active() else WINDOWS

    def sync_button(self):
        s = self.status
        if not s:
            return
        mode = self.selected()
        broken = not s["healthy"] and not s["pending"]
        same = mode == s["configured"]
        if same and broken and s["gpu"]:
            self.button.set_label(t("b_repair", mode))
        elif same:
            self.button.set_label(t("b_same"))
        else:
            self.button.set_label(t("b_switch", mode))
        self.button.set_sensitive(bool(s["gpu"]) and (not same or broken))

    # -- actions --------------------------------------------------------------
    def show_autostart(self, on):
        self.auto.handler_block(self.auto_id)
        self.auto.set_active(on)
        self.auto.handler_unblock(self.auto_id)
        self.auto.set_sensitive(True)

    def set_autostart(self):
        on = self.auto.get_active()
        self.saving = True
        self.auto.set_sensitive(False)

        def work():
            try:
                error = winboat("autostart", "on" if on else "off").get("failed", "")
            except Exception as e:
                error = str(e) or "unknown"
            GLib.idle_add(done, error)

        def done(error):
            self.saving = False
            self.show_autostart(on if not error else not on)
            self.toast(t("auto_failed") if error else t("auto_on" if on else "auto_off"))
            return False
        threading.Thread(target=work, daemon=True).start()

    def show_error(self, code, detail):
        body = t("e_" + code)
        if code != "rollback_failed":
            body += "\n\n" + t("undone")
        d = Adw.AlertDialog(heading=t("failed"), body=body)
        if detail:
            exp = Gtk.Expander(label=t("technical"))
            text = Gtk.Label(label=detail[-600:], wrap=True, selectable=True, xalign=0,
                             wrap_mode=Pango.WrapMode.WORD_CHAR)
            text.set_direction(Gtk.TextDirection.LTR)
            text.add_css_class("monospace")
            exp.set_child(text)
            d.set_extra_child(exp)
        d.add_response("ok", t("ok"))
        d.present(self)

    def confirm(self, heading, body, go, run, risky=False, style=Adw.ResponseAppearance.SUGGESTED):
        d = Adw.AlertDialog(heading=heading, body=body)
        d.add_response("cancel", t("cancel"))
        d.add_response("go", go)
        d.set_response_appearance("go", style)
        d.set_default_response("cancel" if risky else "go")
        d.set_close_response("cancel")
        d.connect("response", lambda _d, r: r == "go" and run())
        d.present(self)

    def ask_switch(self):
        mode, s, wb = self.selected(), self.status, self.winboat
        # Refuse before asking for a password when this computer cannot take the mode.
        code, detail = core.preflight(mode, s["gpu"])
        usable = wb["installed"] and not wb["error"]
        notes = [t("ask_body")]
        if usable:
            notes.append(t("ask_running" if wb["running"] else "ask_winboat"))
        if code == "prepare":
            self.confirm(t("prepare"), "\n\n".join([t("prepare_body")] + notes), t("prepare_go"), lambda: Progress(
                self, ["switch", LINUX], t("prepare"), lambda: self.ask_reboot(t("done"), t("prepared_body"))),
                usable and wb["running"])
            return
        if code:
            self.show_error(code, detail)
            return
        if mode == WINDOWS and s["nvidia_displays"]:
            notes.append(t("ask_display"))
        running = usable and wb["running"]
        self.confirm(t("ask", mode), "\n\n".join(notes), t("go_running" if running else "go"), lambda: Progress(
            self, ["switch", mode], t("p_switch", mode), lambda: self.after(mode)), running)

    def after(self, mode):
        self.refresh()
        if core.cmdline_mode(core.read("/proc/cmdline")) == mode:
            self.toast(t("already", mode))
            return
        self.ask_reboot(t("done"), t("done_body", mode))

    def ask_reboot(self, heading, body):
        self.refresh()
        d = Adw.AlertDialog(heading=heading, body=body)
        d.add_response("later", t("later"))
        d.add_response("now", t("now"))
        d.set_response_appearance("now", Adw.ResponseAppearance.SUGGESTED)
        d.set_close_response("later")
        d.connect("response", lambda _d, r: r == "now" and self.reboot())
        d.present(self)

    def reboot(self):
        # GNOME's own dialog, so open apps can ask to save first.
        for cmd in (["gnome-session-quit", "--reboot"], ["systemctl", "reboot"]):
            try:
                subprocess.Popen(cmd, stdin=subprocess.DEVNULL)
                return
            except OSError:
                continue

    def ask_restore(self):
        self.confirm(t("restore"), t("restore_body"), t("restore_go"), lambda: Progress(
            self, ["restore"], t("p_restore"), lambda: self.ask_reboot(t("restored"), t("restored_body"))),
            True, Adw.ResponseAppearance.DESTRUCTIVE)

    def open_log(self):
        if not os.path.exists(core.LOG_FILE):
            self.toast(t("log_empty"))
            return
        Gtk.FileLauncher(file=Gio.File.new_for_path(core.LOG_FILE)).launch(self, None, None)

    def copy_report(self):
        """Hardware and mode only: no names, passwords or files."""
        s = core.status()
        system = [l for l in core.read("/etc/os-release").splitlines() if l.startswith("PRETTY_NAME")]
        report = {"version": core.VERSION, "system": system, "kernel": os.uname().release, "status": s,
                  "winboat": self.winboat, "cmdline": core.read("/proc/cmdline").split(),
                  "linux": core.preflight(LINUX, s["gpu"]), "windows": core.preflight(WINDOWS, s["gpu"]),
                  "log": core.read(core.LOG_FILE).splitlines()[-40:]}
        self.get_clipboard().set(json.dumps(report, indent=1, ensure_ascii=False))
        self.toast(t("copied"))

    def about(self):
        d = Adw.Dialog(title=t("m_about"), content_width=400)
        icon = Gtk.Image(icon_name=APP_ID, pixel_size=112, margin_bottom=6)
        name = Gtk.Label(label=t("app"), wrap=True, justify=Gtk.Justification.CENTER)
        name.add_css_class("title-1")
        version = Gtk.Label(label=t("ab_version").format(v=core.VERSION), halign=Gtk.Align.CENTER)
        version.add_css_class("gs-tag")
        text = Gtk.Label(label=t("about"), wrap=True, justify=Gtk.Justification.CENTER, max_width_chars=36, margin_top=6)
        text.add_css_class("dim-label")
        rows = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, margin_top=14)
        rows.add_css_class("boxed-list")
        for title, subtitle, url in ((t("ab_by"), AUTHOR, ""), (t("ab_page"), t.latin(PAGE.split("//")[1]), PAGE),
                                     (t("ab_issue"), "", PAGE + "/issues"), (t("ab_license"), t("ab_free"), "")):
            row = Adw.ActionRow(title=title, subtitle=subtitle)
            if not url:
                row.add_css_class("property")
            else:
                row.add_suffix(Gtk.Image(icon_name="adw-external-link-symbolic"))
                row.set_activatable(True)
                row.connect("activated", lambda _r, u=url: Gtk.UriLauncher(uri=u).launch(self, None, None))
            rows.append(row)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin_top=4, margin_bottom=24,
                      margin_start=20, margin_end=20)
        for w in (icon, name, version, text, rows):
            box.append(w)
        view = Adw.ToolbarView(content=box)
        view.add_top_bar(Adw.HeaderBar(show_title=False))
        d.set_child(view)
        d.present(self)


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)

    def do_startup(self):
        Adw.Application.do_startup(self)
        self.apply_direction()
        css = Gtk.CssProvider()
        css.load_from_data(CSS.encode(), -1)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def apply_direction(self):
        Gtk.Widget.set_default_direction(Gtk.TextDirection.RTL if t.rtl else Gtk.TextDirection.LTR)

    def set_language(self, choice):
        t.set(choice)
        self.apply_direction()
        old = self.props.active_window
        Window(self).present()
        if old:
            old.close()

    def do_activate(self):
        win = self.props.active_window or Window(self)
        win.present()


def after_boot():
    """Login check: say once how the last switch turned out, then exit."""
    state = core.load_state()
    seen_file = os.path.join(GLib.get_user_state_dir(), "gpu-switch-seen")
    if state.get("uid") != os.getuid() or state.get("boot_id") == core.boot_id() \
            or core.read(seen_file).strip() == str(state.get("time")):
        return
    s = core.status()
    if s["healthy"] and s["actual"] == state["mode"]:
        title, body = t("with", state["mode"]), t("n_ok")
    else:
        title, body = t("n_bad"), t("n_bad_body")
    try:
        subprocess.run(["notify-send", "-a", t("app"), "-i", APP_ID, title, body], timeout=20)
        os.makedirs(os.path.dirname(seen_file), exist_ok=True)
        with open(seen_file, "w") as f:
            f.write(str(state.get("time")))
    except (OSError, subprocess.SubprocessError):
        pass


if __name__ == "__main__":
    if "--after-boot" in sys.argv:
        after_boot()
    else:
        sys.exit(App().run(None))
