"""Run: python3 test_local.py"""
import os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "container_src"))
import local

d = tempfile.mkdtemp(); src = os.path.join(d, "arma.log"); out = os.path.join(d, "logs")
local.archive(src, out, 3)                                  # nothing there yet
open(src, "w").close(); local.archive(src, out, 3)          # an empty file is not worth a slot
assert not os.path.exists(out)
for i in range(5):
    with open(src, "w") as f: f.write(str(i))
    os.utime(src, (i * 100, i * 100))
    local.archive(src, out, 3); local.archive(src, out, 3)  # unchanged since: no second copy
assert [open(os.path.join(out, f)).read() for f in sorted(os.listdir(out))] == ["2", "3", "4"]
open(os.path.join(out, "19700101-000000-other.vars"), "w").close()
local.archive(src, out, 1)
assert sorted(os.listdir(out)) == ["19700101-000000-other.vars", "19700101-000640-arma.log"]
local.archive_safely(src, "/proc/nowhere", 3)               # cannot write: warns, does not raise
print("ok")
