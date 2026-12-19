"""Run: python3 test_workshop.py (SteamCMD is stubbed)."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "container_src"))
import workshop

def run(codes, guard=""):
    os.environ.update(STEAM_USER="u", STEAM_PASSWORD="pw", STEAM_GUARD_CODE=guard)
    it, used_pw = iter(codes), []
    def call(args, **kw):
        used_pw.append("pw" in args)
        return next(it)
    workshop.subprocess.call = call
    return workshop.run_steamcmd([]), used_pw

assert run([10, 10, 0]) == (0, [False] * 3)                 # timeouts never use the password
assert run([10] * 10) == (10, [False] * 10)                 # bounded
assert run([5, 0]) == (0, [False, True])                    # login failure falls back
assert run([5, 10, 0]) == (0, [False, True, False])         # then resumes cached
assert run([10, 0], guard="x") == (0, [True, False])        # guard code is used once

# download(): the repeats stay in one session, after the login, and a missing mod is an error whatever the exit code
import tempfile
workshop.ARMA_DIR = tempfile.mkdtemp()
sent = []
def steam(commands, arrive):
    sent[:] = commands
    for m in arrive:
        d = os.path.join(workshop.ARMA_DIR, workshop.WORKSHOP, m)
        os.makedirs(d); open(os.path.join(d, "x"), "w").close()
    return 0
workshop.run_steamcmd = lambda c: steam(c, ["1"])
try:
    workshop.download(["1", "2"])
    raise SystemExit("missing mod not reported")
except RuntimeError:
    pass
assert sent[:2] == ["+@ShutdownOnFailedCommand", "0"] and sent.count("2") == workshop.ITEM_ATTEMPTS
workshop.run_steamcmd = lambda c: steam(c, ["2"])
workshop.download(["1", "2"])
assert "1" not in sent
print("ok")
