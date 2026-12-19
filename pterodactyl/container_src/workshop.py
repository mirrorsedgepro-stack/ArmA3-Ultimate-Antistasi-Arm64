import os
import re
import subprocess
import urllib.request

import keys

ARMA_DIR = os.environ.get("ARMA_DIR", "/home/container")
WORKSHOP = "steamapps/workshop/content/107410/"
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_9_3) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/35.0.1916.47 Safari/537.36"  # noqa: E501


def env_defined(key):
    return key in os.environ and len(os.environ[key].strip()) > 0


def lowercase_dir(path):
    """Recursively rename files and directories to lowercase for Linux compatibility."""
    for root, dirs, files in os.walk(path, topdown=False):
        for name in files:
            src = os.path.join(root, name)
            dst = os.path.join(root, name.lower())
            if src != dst and not os.path.exists(dst):
                os.rename(src, dst)
        for name in dirs:
            src = os.path.join(root, name)
            dst = os.path.join(root, name.lower())
            if src != dst and not os.path.exists(dst):
                os.rename(src, dst)


def is_mod_downloaded(mod_id):
    path = os.path.join(ARMA_DIR, WORKSHOP, mod_id)
    if os.path.isdir(path) and len(os.listdir(path)) > 0:
        return True
    return False


STEAMCMD_TIMEOUT = 10  # exit code after "Timeout downloading item"
# SteamCMD gives up on an item after 5 minutes, and quitting then can lose its progress. Asking again in the
# same session carries on with the download. A finished item answers the repeats at once.
ITEM_ATTEMPTS = 8
MAX_TIMEOUT_RETRIES = 10


def run_steamcmd(commands):
    """Run SteamCMD commands as STEAM_USER, preferring the cached session."""
    base = ["/steamcmd/steamcmd.sh", "+@sSteamCmdForcePlatformType", "linux"]
    user = os.environ.get("STEAM_USER", "").strip()
    if not user:
        print("[!] FATAL: STEAM_USER is not set. Configure STEAM_USER and STEAM_PASSWORD in Startup variables.", flush=True)
        return 1

    cached = ["+force_install_dir", ARMA_DIR, "+login", user]

    def retry_cached():
        for _ in range(MAX_TIMEOUT_RETRIES):
            res = subprocess.call(base + cached + commands + ["+quit"], stdin=subprocess.DEVNULL)
            if res != STEAMCMD_TIMEOUT:
                break
            print("\n[!] SteamCMD download timed out; resuming with the cached session.", flush=True)
        return res

    if env_defined("STEAM_GUARD_CODE"):
        code = os.environ["STEAM_GUARD_CODE"].strip()
        login = ["+set_steam_guard_code", code, "+force_install_dir", ARMA_DIR,
                 "+login", user, os.environ.get("STEAM_PASSWORD", "")]
        res = subprocess.call(base + login + commands + ["+quit"])
        return retry_cached() if res == STEAMCMD_TIMEOUT else res

    res = retry_cached()
    # A password login would prompt for Steam Guard again, and can't fix a timeout
    if res in (0, STEAMCMD_TIMEOUT):
        return res
    print(f"\n[!] Cached Steam login unavailable (SteamCMD exited with code {res}); "
          "falling back to password login.", flush=True)
    password = ["+force_install_dir", ARMA_DIR, "+login", user, os.environ.get("STEAM_PASSWORD", "")]
    res = subprocess.call(base + password + commands + ["+quit"])
    return retry_cached() if res == STEAMCMD_TIMEOUT else res


def download(mods):
    missing_mods = [m for m in mods if not is_mod_downloaded(m)]
    for m in mods:
        if is_mod_downloaded(m):
            print(f"Mod {m} is already downloaded and present. Skipping download.", flush=True)

    if not missing_mods:
        print("All workshop mods are already downloaded and present.", flush=True)
        return

    print(f"\n=======================================================", flush=True)
    print(f"Downloading {len(missing_mods)} Workshop Mod(s) in a single session: {', '.join(missing_mods)}...", flush=True)
    print("If prompted, please confirm login ONCE on your Steam Mobile app.", flush=True)
    print(f"=======================================================\n", flush=True)

    # Set after the login, so a failed login still ends SteamCMD
    commands = ["+@ShutdownOnFailedCommand", "0"]
    for mod_id in missing_mods:
        commands.extend(["+workshop_download_item", "107410", mod_id, "validate"] * ITEM_ATTEMPTS)

    res = run_steamcmd(commands)
    # With ShutdownOnFailedCommand off the exit code no longer says whether every item arrived
    failed = [m for m in missing_mods if not is_mod_downloaded(m)]
    if failed:
        print(f"\n[!] WARNING: SteamCMD exited with code {res}; still missing: {', '.join(failed)}", flush=True)
        raise RuntimeError(f"{len(failed)} Workshop mod(s) not downloaded (SteamCMD exit code {res})")


def preset(mod_file):
    if mod_file.startswith("http"):
        req = urllib.request.Request(
            mod_file,
            headers={"User-Agent": USER_AGENT},
        )
        remote = urllib.request.urlopen(req)
        with open("preset.html", "wb") as f:
            f.write(remote.read())
        mod_file = "preset.html"
    mods = []
    moddirs = []
    with open(mod_file) as f:
        html = f.read()
        regex = r"filedetails\/\?id=(\d+)\""
        matches = re.finditer(regex, html, re.MULTILINE)
        for _, match in enumerate(matches, start=1):
            mods.append(match.group(1))
            moddir = WORKSHOP + match.group(1)
            moddirs.append(moddir)
        try:
            download(mods)
        except RuntimeError as e:
            print(f"[!] Workshop preset download error: {e}", flush=True)
            import sys
            sys.exit(1)
        for moddir in moddirs:
            full_moddir = os.path.join(ARMA_DIR, moddir)
            if os.path.exists(full_moddir):
                lowercase_dir(full_moddir)
                keys.copy(full_moddir)
    return moddirs
