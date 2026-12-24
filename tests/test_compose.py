"""python3 tests/test_compose.py: WinBoat settings must survive a round trip unchanged."""
import copy
import os

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../package/usr/lib/gpu-switch")
src = open(root + "/gs_winboat.py").read().replace("/usr/lib/gpu-switch", root)
m = {"__name__": "gs_winboat"}
exec(compile(src, "gs_winboat.py", "exec"), m)

gpu = {"group": "14", "funcs": [{"addr": "0000:01:00.0"}, {"addr": "0000:01:00.1"}]}
doc = {"services": {"windows": {
    "environment": {"PASSWORD": "0189", "CPU_CORES": "8", "ARGUMENTS": "-qmp tcp:0.0.0.0:7149,server,wait=off"},
    "ports": ["127.0.0.1:47300-47309:3389/tcp"], "privileged": True, "devices": ["/dev/kvm"]}}}
load = lambda text: m["yaml"].load(text, m["Loader"])

assert 'PASSWORD: "0189"' in m["dump"](doc), "a password with a leading zero must stay quoted"
win = copy.deepcopy(doc)
m["edit"](win, "windows", gpu, "")
svc = win["services"]["windows"]
assert "vfio-pci,host=01:00.0,multifunction=on" in svc["environment"]["ARGUMENTS"]
assert "/dev/vfio/14" in svc["devices"]
back = load(m["dump"](win))
m["edit"](back, "linux", gpu, "")
assert back == doc
print("ok")
