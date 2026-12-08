#!/usr/bin/env python3
"""Rofi-based WiFi manager for ConnMan over D-Bus (Gio)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from typing import Any

from gi.repository import Gio, GLib

CONNMAN_BUS = "net.connman"
MANAGER_PATH = "/"
MANAGER_IFACE = "net.connman.Manager"
TECH_IFACE = "net.connman.Technology"
SERVICE_IFACE = "net.connman.Service"
AGENT_IFACE = "net.connman.Agent"
AGENT_PATH = "/org/pranav/ConnmanWifiAgent"

AGENT_XML = """
<node>
  <interface name="net.connman.Agent">
    <method name="Release"/>
    <method name="ReportError">
      <arg type="o" name="service" direction="in"/>
      <arg type="s" name="error" direction="in"/>
    </method>
    <method name="RequestBrowser">
      <arg type="o" name="service" direction="in"/>
      <arg type="s" name="url" direction="in"/>
    </method>
    <method name="RequestInput">
      <arg type="o" name="service" direction="in"/>
      <arg type="a{sv}" name="fields" direction="in"/>
      <arg type="a{sv}" name="response" direction="out"/>
    </method>
    <method name="Cancel"/>
  </interface>
</node>
"""


def notify(title: str, body: str = "", urgency: str = "normal") -> None:
    """Send a desktop notification via notify-send."""
    cmd = ["notify-send", "-u", urgency, title]
    if body:
        cmd.append(body)
    subprocess.run(cmd, check=False)


def rofi_dmenu(
    options: list[str],
    prompt: str,
    *,
    password: bool = False,
    lines: int = 12,
) -> str | None:
    """Show a Rofi dmenu prompt and return the chosen line, or None if cancelled."""
    cmd = ["rofi", "-dmenu", "-i", "-p", prompt]
    if password:
        cmd.extend(["-password", "-no-fixed-num-lines", "-theme-str", "window { width: 32%; }"])
    else:
        cmd.extend(["-theme-str", f"listview {{ lines: {min(max(len(options), 1), lines)}; }}"])

    proc = subprocess.run(
        cmd,
        input="\n".join(options),
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        return None
    choice = proc.stdout.strip("\n")
    return choice if choice else None


def dbus_call(
    bus: Gio.DBusConnection,
    path: str,
    iface: str,
    method: str,
    params: GLib.Variant | None = None,
    reply_type: GLib.VariantType | None = None,
    timeout_ms: int = 10000,
) -> GLib.Variant | None:
    """Execute a synchronous D-Bus method call against net.connman."""
    return bus.call_sync(
        CONNMAN_BUS,
        path,
        iface,
        method,
        params,
        reply_type,
        Gio.DBusCallFlags.NONE,
        timeout_ms,
        None,
    )


def get_wifi_technology(bus: Gio.DBusConnection) -> tuple[str | None, dict[str, Any]]:
    """Return (object_path, properties) for the WiFi technology, or (None, {})."""
    res = dbus_call(
        bus,
        MANAGER_PATH,
        MANAGER_IFACE,
        "GetTechnologies",
        reply_type=GLib.VariantType("(a(oa{sv}))"),
    )
    if not res:
        return None, {}
    for path, props in res.unpack()[0]:
        if props.get("Type") == "wifi":
            return path, props
    return None, {}


def set_wifi_powered(bus: Gio.DBusConnection, tech_path: str, powered: bool) -> None:
    """Enable or disable the WiFi radio via ConnMan Technology."""
    dbus_call(
        bus,
        tech_path,
        TECH_IFACE,
        "SetProperty",
        GLib.Variant("(sv)", ("Powered", GLib.Variant("b", powered))),
    )


def scan_wifi(bus: Gio.DBusConnection, tech_path: str) -> None:
    """Trigger a WiFi scan, ignoring transient busy errors."""
    try:
        dbus_call(bus, tech_path, TECH_IFACE, "Scan", timeout_ms=15000)
    except GLib.Error:
        pass


def get_wifi_services(bus: Gio.DBusConnection) -> list[dict[str, Any]]:
    """Return discovered WiFi services sorted by active, saved, then signal strength."""
    res = dbus_call(
        bus,
        MANAGER_PATH,
        MANAGER_IFACE,
        "GetServices",
        reply_type=GLib.VariantType("(a(oa{sv}))"),
    )
    if not res:
        return []

    services: list[dict[str, Any]] = []
    for path, props in res.unpack()[0]:
        if props.get("Type") != "wifi":
            continue
        state = str(props.get("State", "idle"))
        name = str(props.get("Name") or "<Hidden Network>")
        services.append(
            {
                "path": path,
                "name": name,
                "state": state,
                "connected": state in ("online", "ready"),
                "strength": int(props.get("Strength", 0)),
                "favorite": bool(props.get("Favorite", False)),
                "security": list(props.get("Security", [])),
            }
        )

    services.sort(
        key=lambda s: (s["connected"], s["favorite"], s["strength"], s["name"].lower()),
        reverse=True,
    )
    return services


class ConnmanRofiAgent:
    """Temporary net.connman.Agent prompting via Rofi for credentials."""

    def __init__(self, bus: Gio.DBusConnection, ssid_hint: str) -> None:
        self.bus = bus
        self.ssid_hint = ssid_hint
        self.reg_id: int | None = None

    def register(self) -> None:
        node = Gio.DBusNodeInfo.new_for_xml(AGENT_XML)
        self.reg_id = self.bus.register_object(
            AGENT_PATH,
            node.interfaces[0],
            self._on_method_call,
            None,
            None,
        )
        dbus_call(bus=self.bus, path=MANAGER_PATH, iface=MANAGER_IFACE, method="RegisterAgent", params=GLib.Variant("(o)", (AGENT_PATH,)))

    def unregister(self) -> None:
        try:
            dbus_call(self.bus, MANAGER_PATH, MANAGER_IFACE, "UnregisterAgent", GLib.Variant("(o)", (AGENT_PATH,)))
        except GLib.Error:
            pass
        if self.reg_id is not None:
            self.bus.unregister_object(self.reg_id)
            self.reg_id = None

    def _on_method_call(
        self,
        _conn: Gio.DBusConnection,
        _sender: str,
        _obj_path: str,
        _iface_name: str,
        method_name: str,
        parameters: GLib.Variant,
        invocation: Gio.DBusMethodInvocation,
    ) -> None:
        if method_name in ("Release", "Cancel"):
            invocation.return_value(None)
            return

        if method_name == "ReportError":
            _svc, err = parameters.unpack()
            notify("WiFi Error", str(err), urgency="critical")
            invocation.return_value(None)
            return

        if method_name == "RequestBrowser":
            _svc, url = parameters.unpack()
            subprocess.Popen(["xdg-open", str(url)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            invocation.return_value(None)
            return

        if method_name == "RequestInput":
            _svc, fields = parameters.unpack()
            response: dict[str, GLib.Variant] = {}
            for key in fields:
                is_secret = key in ("Passphrase", "PreviousPassphrase")
                val = rofi_dmenu([], f"{key} ({self.ssid_hint})", password=is_secret)
                if val is None:
                    invocation.return_dbus_error("net.connman.Agent.Error.Canceled", "User canceled input")
                    return
                response[key] = GLib.Variant("s", val)
            invocation.return_value(GLib.Variant("(a{sv})", (response,)))


def connect_service(bus: Gio.DBusConnection, service: dict[str, Any]) -> bool:
    """Connect to a ConnMan WiFi service, using a Rofi Agent if input is needed."""
    agent = ConnmanRofiAgent(bus, service["name"])
    agent.register()
    loop = GLib.MainLoop()
    outcome: dict[str, Any] = {"ok": False, "error": None}

    def on_done(conn: Gio.DBusConnection, res: Gio.AsyncResult) -> None:
        try:
            conn.call_finish(res)
            outcome["ok"] = True
        except GLib.Error as exc:
            outcome["error"] = exc.message
        finally:
            loop.quit()

    try:
        bus.call(
            CONNMAN_BUS,
            service["path"],
            SERVICE_IFACE,
            "Connect",
            None,
            None,
            Gio.DBusCallFlags.NONE,
            45000,
            None,
            on_done,
        )
        loop.run()
    finally:
        agent.unregister()

    if outcome["ok"]:
        notify("WiFi Connected", f"Connected to {service['name']}")
        return True
    err_msg = str(outcome["error"] or "Connection failed")
    if "Canceled" not in err_msg:
        notify("WiFi Connection Failed", f"{service['name']}: {err_msg}", urgency="critical")
    return False


def forget_menu(bus: Gio.DBusConnection) -> None:
    """Prompt to forget one of the saved (Favorite) WiFi networks."""
    saved = [svc for svc in get_wifi_services(bus) if svc["favorite"]]
    if not saved:
        notify("WiFi", "No saved WiFi networks to forget")
        return

    row_map = {f"{svc['name']}  ({svc['strength']}%)": svc for svc in saved}
    picked = rofi_dmenu(list(row_map.keys()), "Forget WiFi")
    if not picked or picked not in row_map:
        return

    svc = row_map[picked]
    confirm = rofi_dmenu(["No", "Yes"], f"Forget '{svc['name']}'?")
    if confirm != "Yes":
        return

    try:
        dbus_call(bus, svc["path"], SERVICE_IFACE, "Remove")
        notify("WiFi Forgotten", f"Removed saved network {svc['name']}")
    except GLib.Error as exc:
        notify("WiFi Error", exc.message, urgency="critical")


def format_service_row(svc: dict[str, Any]) -> str:
    """Format a WiFi network entry for Rofi display."""
    prefix = "✓ " if svc["connected"] else "  "
    saved = "  ★" if svc["favorite"] else ""
    sec = [s for s in svc["security"] if s != "none"]
    lock = "  " if sec else "  "
    return f"{prefix}{svc['name']}   [{svc['strength']}%]{saved}{lock}"


def main_menu(bus: Gio.DBusConnection) -> None:
    """Display the interactive Rofi WiFi control menu."""
    while True:
        tech_path, tech_props = get_wifi_technology(bus)
        if not tech_path:
            notify("WiFi Error", "No WiFi device found in ConnMan", urgency="critical")
            return

        powered = bool(tech_props.get("Powered", False))
        actions: dict[str, tuple[str, Any]] = {}
        rows: list[str] = []

        if not powered:
            rows.append("󰖩  Enable WiFi")
            actions[rows[-1]] = ("power", True)
            rows.append("  Open Full Network GUI (connman-gtk)")
            actions[rows[-1]] = ("gui", None)
            picked = rofi_dmenu(rows, "WiFi (Off)")
            if not picked or picked not in actions:
                return
            kind, payload = actions[picked]
            if kind == "power":
                set_wifi_powered(bus, tech_path, True)
                notify("WiFi", "WiFi enabled")
                scan_wifi(bus, tech_path)
                continue
            subprocess.Popen(["connman-gtk"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return

        services = get_wifi_services(bus)
        active = next((s for s in services if s["connected"]), None)

        for svc in services:
            label = format_service_row(svc)
            while label in actions:
                label += " "
            rows.append(label)
            actions[label] = ("connect", svc)

        rows.append("󰑐  Rescan WiFi")
        actions[rows[-1]] = ("rescan", None)
        if active:
            rows.append(f"󰀂  Disconnect ({active['name']})")
            actions[rows[-1]] = ("disconnect", active)
        if any(s["favorite"] for s in services):
            rows.append("  Forget a Saved Network...")
            actions[rows[-1]] = ("forget", None)
        rows.append("󰖪  Disable WiFi")
        actions[rows[-1]] = ("power", False)
        rows.append("  Open Full Network GUI (connman-gtk)")
        actions[rows[-1]] = ("gui", None)

        prompt = f"WiFi ({active['name']})" if active else "WiFi"
        picked = rofi_dmenu(rows, prompt)
        if not picked or picked not in actions:
            return

        kind, payload = actions[picked]
        if kind == "rescan":
            notify("WiFi", "Scanning for networks...", urgency="low")
            scan_wifi(bus, tech_path)
            continue
        if kind == "power":
            set_wifi_powered(bus, tech_path, bool(payload))
            notify("WiFi", "WiFi disabled")
            return
        if kind == "disconnect":
            dbus_call(bus, payload["path"], SERVICE_IFACE, "Disconnect")
            notify("WiFi", f"Disconnected from {payload['name']}")
            return
        if kind == "forget":
            forget_menu(bus)
            return
        if kind == "gui":
            subprocess.Popen(["connman-gtk"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        if kind == "connect":
            if payload["connected"]:
                notify("WiFi", f"Already connected to {payload['name']}")
                return
            connect_service(bus, payload)
            return


def list_only(bus: Gio.DBusConnection) -> None:
    """Print WiFi power state and discovered services without modifying state."""
    tech_path, tech_props = get_wifi_technology(bus)
    print(f"tech={tech_path} powered={tech_props.get('Powered')}")
    for svc in get_wifi_services(bus):
        print(
            f"  {svc['name']} | state={svc['state']} | strength={svc['strength']}% "
            f"| saved={svc['favorite']} | sec={svc['security']}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Rofi WiFi controller for ConnMan")
    parser.add_argument("--forget", action="store_true", help="Open saved-network removal menu")
    parser.add_argument("--list-only", action="store_true", help="Print WiFi status/services and exit")
    args = parser.parse_args()

    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    if args.list_only:
        list_only(bus)
        return 0
    if args.forget:
        forget_menu(bus)
        return 0
    main_menu(bus)
    return 0


if __name__ == "__main__":
    sys.exit(main())
