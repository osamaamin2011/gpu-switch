"""Read-only detection shared by the window and the privileged helper."""
import glob
import json
import os
import re
import subprocess

DROPIN = "/etc/default/grub.d/99-gpu-switch.cfg"
STATE_DIR = "/var/lib/gpu-switch"
STATE_FILE = STATE_DIR + "/state.json"
LOG_FILE = "/var/log/gpu-switch.log"
GRUB_CFG = "/boot/grub/grub.cfg"
WINDOWS, LINUX = "windows", "linux"
NVIDIA_NAME = re.compile(r"^(nvidia([_-].*)?|nouveau|nova[_-](core|drm))$")
NVIDIA_KO = re.compile(r"^nvidia(-current)?\.ko(\.\w+)?$")
VERSION = "2.1.0"


def read(path, default=""):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return default


def _driver(dev):
    try:
        return os.path.basename(os.readlink(dev + "/driver"))
    except OSError:
        return ""


def nvidia_slots():
    return sorted({os.path.basename(d).rsplit(".", 1)[0] for d in glob.glob("/sys/bus/pci/devices/*")
                   if read(d + "/vendor").strip() == "0x10de" and read(d + "/class").startswith("0x03")})


def find_gpu():
    """The NVIDIA display device and every other function in its slot."""
    for dev in sorted(glob.glob("/sys/bus/pci/devices/*")):
        if read(dev + "/vendor").strip() != "0x10de":
            continue
        if not read(dev + "/class").startswith("0x03"):
            continue
        slot = os.path.basename(dev).rsplit(".", 1)[0]
        funcs = []
        for path in sorted(glob.glob("/sys/bus/pci/devices/%s.*" % slot)):
            funcs.append({
                "addr": os.path.basename(path),
                "id": read(path + "/vendor").strip()[2:] + ":" + read(path + "/device").strip()[2:],
                "driver": _driver(path),
                "class": read(path + "/class").strip(),
            })
        group = ""
        others = []
        try:
            group = os.path.basename(os.readlink(dev + "/iommu_group"))
            for path in glob.glob("/sys/kernel/iommu_groups/%s/devices/*" % group):
                name = os.path.basename(path)
                # PCI bridges (class 0x06) may legitimately share the group.
                if name.rsplit(".", 1)[0] != slot and not read(path + "/class").startswith("0x06"):
                    others.append(name)
        except OSError:
            pass
        return {"addr": os.path.basename(dev), "driver": _driver(dev), "funcs": funcs,
                "group": group, "group_others": others, "name": gpu_name(dev)}
    return None


def gpu_name(dev):
    want = read(dev + "/device").strip()[2:]
    in_nvidia = False
    for line in read("/usr/share/misc/pci.ids", read("/usr/share/hwdata/pci.ids")).splitlines():
        if line.startswith("10de"):
            in_nvidia = True
        elif in_nvidia and line and line[0] not in "\t#":
            break
        elif in_nvidia and line.startswith("\t" + want):
            m = re.search(r"\[(.+)\]", line)
            return (m.group(1) if m else line.split(None, 1)[1]).strip()
    return "NVIDIA GPU"


def displays():
    """(connectors lit by NVIDIA, connectors lit by any other GPU)"""
    nvidia, other = [], []
    for conn in sorted(glob.glob("/sys/class/drm/card*-*")):
        if read(conn + "/status").strip() != "connected":
            continue
        name = os.path.basename(conn).split("-", 1)[1]
        card = os.path.dirname(os.path.realpath(conn))
        vendor = read(card + "/device/vendor").strip()
        (nvidia if vendor == "0x10de" else other).append(name)
    return nvidia, other


def cmdline_mode(text):
    return WINDOWS if re.search(r"\bvfio[-_]pci\.ids=", text) else LINUX


def configured_mode():
    m = re.search(r"^# mode: (\w+)", read(DROPIN), re.M)
    if m:
        return m.group(1)
    line = [l for l in read("/etc/default/grub").splitlines() if l.startswith("GRUB_CMDLINE_LINUX")]
    return cmdline_mode(" ".join(line))


def boot_lines():
    """Every normal (non-recovery) entry of this system in grub.cfg, first one first."""
    out, section = [], ""
    for line in read(GRUB_CFG).splitlines():
        m = re.match(r"### (BEGIN|END) (\S+) ###", line)
        if m:
            section = m.group(2) if m.group(1) == "BEGIN" else ""
        elif "10_linux" in section and re.match(r"\s*linux(efi)?\s+\S*vmlinuz", line) \
                and not re.search(r"\s(recovery|single)(\s|$)", line):
            out.append(line.strip())
    return out


def iommu_param():
    """Kernel parameters that turn the IOMMU on. AMD needs only passthrough mode."""
    return ["intel_iommu=on", "iommu=pt"] if "GenuineIntel" in read("/proc/cpuinfo") else ["iommu=pt"]


def xorg_forces_nvidia():
    """Hand-written X11 config naming the NVIDIA driver would leave X without a screen."""
    for path in ["/etc/X11/xorg.conf"] + glob.glob("/etc/X11/xorg.conf.d/*.conf"):
        if re.search(r'^\s*Driver\s+"(nvidia|nouveau)"', read(path), re.M | re.I):
            return path
    return ""


def other_switcher(gpu):
    """Another tool that already decides which driver owns the GPU."""
    for path in glob.glob("/etc/driverctl.d/*"):
        if gpu and gpu["addr"] in path:
            return "driverctl"
    if os.path.exists("/usr/bin/supergfxctl") or os.path.exists("/usr/bin/supergfxd"):
        return "supergfxctl"
    if os.path.exists("/usr/bin/system76-power"):
        return "system76-power"
    return ""


def preflight(mode, gpu):
    """(code, detail) of the first reason this machine cannot take the mode; ("", "") if none.

    "prepare" is not a failure: the IOMMU has to be switched on by one restart first.
    """
    if not gpu:
        return "no_gpu", ""
    if len(nvidia_slots()) > 1:
        return "multi_gpu", ", ".join(nvidia_slots())
    if not (os.path.exists("/usr/sbin/update-grub") and os.path.exists("/usr/sbin/update-initramfs")
            and os.path.exists(GRUB_CFG)):
        return "no_grub", ""
    tool = other_switcher(gpu)
    if tool:
        return "conflict", tool
    if mode == LINUX:
        return "", ""
    if not displays()[1]:
        return "no_igpu_display", ""
    path = xorg_forces_nvidia()
    if path:
        return "xorg_conf", path
    if not gpu["group"]:
        tables = "/sys/firmware/acpi/tables/"
        if not (os.path.exists(tables + "DMAR") or os.path.exists(tables + "IVRS")):
            return "no_iommu", ""
        on = set(read("/proc/cmdline").split())
        return ("no_iommu", "") if set(iommu_param()) <= on else ("prepare", "")
    if gpu["group_others"]:
        return "iommu_shared", ", ".join(gpu["group_others"])
    return "", ""


def default_boot_line():
    lines = boot_lines()
    return lines[0] if lines else ""


def nvidia_module_for(version):
    for root, _dirs, files in os.walk("/lib/modules/%s" % version):
        for f in files:
            if NVIDIA_KO.match(f):
                return os.path.join(root, f)
    return ""


def load_state():
    try:
        return json.loads(read(STATE_FILE) or "{}")
    except ValueError:
        return {}


def boot_id():
    return read("/proc/sys/kernel/random/boot_id").strip()


def status():
    gpu = find_gpu()
    booted = cmdline_mode(read("/proc/cmdline"))
    configured = configured_mode()
    nv, other = displays()
    s = {"gpu": gpu, "booted": booted, "configured": configured,
         "pending": booted != configured, "nvidia_displays": nv, "other_displays": other,
         "healthy": False, "actual": "none"}
    if gpu:
        drivers = [f["driver"] for f in gpu["funcs"]]
        if gpu["driver"] == "vfio-pci":
            s["actual"] = WINDOWS
            s["healthy"] = booted == WINDOWS and all(d == "vfio-pci" for d in drivers)
        elif gpu["driver"] == "nvidia":
            s["actual"] = LINUX
            s["healthy"] = booted == LINUX and \
                os.path.isdir("/proc/driver/nvidia/gpus/" + gpu["addr"])
        elif gpu["driver"] == "nouveau":
            s["actual"] = LINUX
            s["healthy"] = booted == LINUX
    return s


def run(cmd, timeout=600, **kw):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                          errors="replace", timeout=timeout, **kw)
