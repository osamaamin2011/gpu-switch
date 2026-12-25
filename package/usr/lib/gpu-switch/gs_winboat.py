"""WinBoat side. Runs as the desktop user, never as root.

Only docker-compose.yml is edited. The Windows disk lives in a bind mount and
is not touched when the container is recreated.
"""
import json
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, "/usr/lib/gpu-switch")
import yaml  # noqa: E402
from gs_core import run, LINUX, WINDOWS  # noqa: E402

HOME = os.path.expanduser("~")
DIR = HOME + "/.winboat"
COMPOSE = DIR + "/docker-compose.yml"
CONFIG = DIR + "/winboat.config.json"
SAVED = DIR + "/gpu-switch-saved.json"
ORIGINAL = DIR + "/docker-compose.gpu-switch-original.yml"
AUTOSTART = "on-failure"  # what WinBoat itself writes for "Auto Start Container"


class Loader(yaml.SafeLoader):
    """YAML 1.2 scalars, as Docker Compose reads them (3389:3389 is text, 'yes' is text)."""


Loader.yaml_implicit_resolvers = {}
for tag, rx, first in (
        ("bool", r"^(?:true|True|TRUE|false|False|FALSE)$", "tTfF"),
        ("null", r"^(?:~|null|Null|NULL|)$", ["~", "n", "N", ""]),
        ("int", r"^[-+]?(?:0|[1-9][0-9]*)$", "-+0123456789"),
        ("float", r"^[-+]?(?:[0-9]+\.[0-9]*|\.[0-9]+)(?:[eE][-+]?[0-9]+)?$", "-+.0123456789")):
    Loader.add_implicit_resolver("tag:yaml.org,2002:" + tag, re.compile(rx), list(first))


class Dumper(yaml.SafeDumper):
    """Quotes any text another YAML reader could take for a number.

    PyYAML leaves '0189' bare, and Docker and WinBoat then read it as 189.
    """


def _text(dumper, value):
    plain = re.fullmatch(r"[A-Za-z_./$\-][^\n]*", value) and not re.fullmatch(r"[-+.\d][\w.+-]*", value)
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=None if plain else '"')


Dumper.add_representer(str, _text)


def dump(doc):
    return yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=10000)


def load():
    with open(COMPOSE, encoding="utf-8") as f:
        return yaml.load(f, Loader)


def service(doc):
    services = doc["services"]
    return services["windows"] if "windows" in services else next(iter(services.values()))


def _split_args(text, addrs):
    """Separate '-device vfio-pci,host=<our gpu>' pairs from everything else."""
    tokens, keep, gpu, i = (text or "").split(), [], [], 0
    while i < len(tokens):
        nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
        if tokens[i] == "-device" and nxt.startswith("vfio-pci,"):
            m = re.search(r"host=([0-9a-fA-F:.]+)", nxt)
            host = m.group(1).lower() if m else ""
            host = host if host.count(":") == 2 else "0000:" + host
            if host in addrs:
                gpu += [tokens[i], nxt]
                i += 2
                continue
        keep.append(tokens[i])
        i += 1
    return keep, gpu


def edit(doc, mode, gpu, saved):
    """Change doc in place; return the GPU arguments that were removed, if any."""
    addrs = [f["addr"].lower() for f in gpu["funcs"]]
    svc = service(doc)
    env = svc.setdefault("environment", {})
    as_list = isinstance(env, list)
    if as_list:
        old = next((e.split("=", 1)[1] for e in env if e.startswith("ARGUMENTS=")), "")
    else:
        old = env.get("ARGUMENTS") or ""
    keep, current = _split_args(old, addrs)
    devices = [d for d in (svc.get("devices") or []) if not str(d).startswith("/dev/vfio/")]
    if mode == WINDOWS:
        args = current
        if not args and saved:
            _rest, args = _split_args(saved, addrs)
        if len(args) != 2 * len(addrs):
            args = []
            for n, addr in enumerate(addrs):
                short = addr[5:] if addr.startswith("0000:") else addr
                args += ["-device", "vfio-pci,host=" + short + (",multifunction=on" if n == 0 else "")]
        keep = keep + args
        devices += ["/dev/vfio/vfio", "/dev/vfio/" + gpu["group"]]
    new = " ".join(keep)
    if as_list:
        env[:] = [e for e in env if not e.startswith("ARGUMENTS=")] + (["ARGUMENTS=" + new] if new else [])
    elif new or "ARGUMENTS" in env:
        env["ARGUMENTS"] = new
    if devices or "devices" in svc:
        svc["devices"] = devices
    return " ".join(current)


def container_name(doc):
    return service(doc).get("container_name", "WinBoat")


def docker_ready():
    return run(["docker", "info", "--format", "{{.ServerVersion}}"], 30)


def container(name):
    r = run(["docker", "container", "inspect", name], 30)
    try:
        return json.loads(r.stdout)[0] if r.returncode == 0 else None
    except (ValueError, IndexError):
        return None


def container_matches(info, doc):
    svc = service(doc)
    env = svc.get("environment") or {}
    want = env.get("ARGUMENTS", "") if isinstance(env, dict) else \
        next((e.split("=", 1)[1] for e in env if e.startswith("ARGUMENTS=")), "")
    have = next((e.split("=", 1)[1] for e in info["Config"]["Env"] or []
                 if e.startswith("ARGUMENTS=")), "")
    want_dev = {str(d).split(":")[0] for d in svc.get("devices") or [] if str(d).startswith("/dev/vfio")}
    have_dev = {d["PathOnHost"] for d in info["HostConfig"].get("Devices") or []
                if d["PathOnHost"].startswith("/dev/vfio")}
    return want.split() == have.split() and want_dev == have_dev


def policy(c):
    return (c["HostConfig"].get("RestartPolicy") or {}).get("Name") or "no"


def keep_policy(c, doc):
    """A container told not to start with the computer stays that way when it is recreated."""
    if c is not None and policy(c) == "no" and service(doc).get("restart", "no") != "no":
        service(doc)["restart"] = "no"


def autostart(on):
    """The same setting as WinBoat's own "Auto Start Container". Windows is not stopped or restarted."""
    before = open(COMPOSE, encoding="utf-8").read()
    doc = load()
    name, value = container_name(doc), AUTOSTART if on else "no"
    c = container(name)
    if c is None and docker_ready().returncode:
        raise RuntimeError("Docker is not running")
    if service(doc).get("restart", "no") != value:
        service(doc)["restart"] = value
        write_private(COMPOSE, dump(doc))
    if c is not None and policy(c) != value:
        r = run(["docker", "update", "--restart", value, name], 30)
        if r.returncode:
            write_private(COMPOSE, before)
            raise RuntimeError(r.stdout.strip()[-300:])


def _unquoted_number(text):
    return bool(re.search(r"^\s*(PASSWORD|USERNAME):\s*0\d+\s*$", text, re.M))


def write_private(path, text):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    if os.path.exists(path):
        shutil.copymode(path, tmp)
    os.replace(tmp, path)


def recreate():
    r = run(["docker", "compose", "-f", COMPOSE, "create", "--force-recreate", "--pull", "never", "--no-build"],
            180, cwd=DIR)
    if r.returncode:
        raise RuntimeError(r.stdout.strip()[-600:])


def info():
    """What the window and the helper need to know, without changing anything."""
    out = {"installed": os.path.isfile(COMPOSE), "running": False, "gpu": False, "autostart": False, "error": ""}
    if not out["installed"]:
        return out
    try:
        if json.loads(open(CONFIG, encoding="utf-8").read()).get("containerRuntime", "Docker") != "Docker":
            out["error"] = "runtime"
            return out
    except (OSError, ValueError):
        pass
    try:
        doc = load()
        svc = service(doc)
        out["gpu"] = any(str(d).startswith("/dev/vfio/") for d in svc.get("devices") or [])
        c = container(container_name(doc))
        out["running"] = bool(c and c["State"]["Running"])
        out["autostart"] = (policy(c) if c else svc.get("restart", "no")) != "no"
        if c is None and docker_ready().returncode:
            out["error"] = "docker"
    except Exception as e:  # malformed file: report it, change nothing
        out["error"] = "compose: %s" % e
    return out


def stop():
    name = container_name(load())
    c = container(name)
    if c and c["State"]["Running"]:
        # Docker sends an ACPI shutdown; Windows gets over two minutes to close.
        r = run(["docker", "stop", "-t", "150", name], 200)
        c = container(name)
        if r.returncode or (c and c["State"]["Running"]):
            raise RuntimeError("Windows did not shut down: " + r.stdout.strip()[-300:])


def apply(mode, gpu):
    before = open(COMPOSE, encoding="utf-8").read()
    doc = load()
    if not os.path.exists(ORIGINAL):
        shutil.copy2(COMPOSE, ORIGINAL)
        os.chmod(ORIGINAL, 0o600)
    try:
        saved = json.load(open(SAVED)).get("args", "")
    except (OSError, ValueError):
        saved = ""
    plain = yaml.load(before, Loader)
    removed = edit(doc, mode, gpu, saved)
    if mode == LINUX and removed:
        write_private(SAVED, json.dumps({"args": removed}))
    c = container(container_name(doc))
    keep_policy(c, doc)
    # Also rewrite a file saved by 1.0.0, which could lose the quotes around a password.
    if doc != plain or _unquoted_number(before):
        write_private(COMPOSE, dump(doc))
    try:
        if c is not None and not container_matches(c, doc):
            recreate()
    except Exception:
        write_private(COMPOSE, before)
        raise
    return before


def undo(before):
    write_private(COMPOSE, before)
    doc = load()
    c = container(container_name(doc))
    if c is None or not container_matches(c, doc):
        plain = service(doc).get("restart")
        keep_policy(c, doc)
        if service(doc).get("restart") != plain:
            write_private(COMPOSE, dump(doc))
        recreate()


def main():
    action = sys.argv[1]
    try:
        if action == "info":
            out = info()
        elif action == "stop":
            stop()
            out = {}
        elif action == "autostart":
            autostart(sys.argv[2] == "on")
            out = {}
        elif action == "apply":
            out = {"before": apply(sys.argv[2], json.loads(sys.argv[3]))}
        elif action == "undo":
            undo(sys.stdin.read())
            out = {}
        print(json.dumps(out))
    except Exception as e:
        print(json.dumps({"failed": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
