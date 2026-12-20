import os
import re
import shlex
import shutil
import subprocess
import sys
from string import Template

import local
import workshop

ARMA_DIR = os.environ.get("ARMA_DIR", "/home/container")
DEFAULT_CONFIGS = "/opt/arma3/default_configs"


def mod_param(name, mods):
    if not mods:
        return ""
    return ' -{}="{}" '.format(name, ";".join(mods))


def env_defined(key):
    return key in os.environ and len(os.environ[key]) > 0


def ensure_layout():
    for sub in ["configs", "configs/profiles", "mpmissions", "mods", "servermods", "keys"]:
        os.makedirs(os.path.join(ARMA_DIR, sub), exist_ok=True)
    if os.path.isdir(DEFAULT_CONFIGS):
        for fname in os.listdir(DEFAULT_CONFIGS):
            dst = os.path.join(ARMA_DIR, "configs", fname)
            if not os.path.exists(dst):
                shutil.copy2(os.path.join(DEFAULT_CONFIGS, fname), dst)
                print(f"Seeded default config: {dst}", flush=True)


ensure_layout()

CONFIG_FILE = os.environ.get("ARMA_CONFIG", "main.cfg")
PORT = os.environ.get("PORT") or os.environ.get("SERVER_PORT", "2302")
KEYS = os.path.join(ARMA_DIR, "keys")

if env_defined("CLEAR_KEYS") and os.environ["CLEAR_KEYS"] == "true" and os.path.isdir(KEYS):
    shutil.rmtree(KEYS)
if not os.path.isdir(KEYS):
    if os.path.exists(KEYS):
        os.remove(KEYS)
    os.makedirs(KEYS)

if os.environ.get("SKIP_INSTALL", "false") in ["", "false"]:
    raw_bin_check = os.environ.get("ARMA_BINARY", "./arma3server_x64").strip()
    if not os.path.exists(raw_bin_check):
        print("\n=======================================================", flush=True)
        print("Downloading Arma 3 Dedicated Server files (AppID 233780)...", flush=True)
        print("=======================================================\n", flush=True)
        steamcmd = ["+app_update", "233780"]
        if env_defined("STEAM_BRANCH"):
            steamcmd.extend(["-beta", os.environ["STEAM_BRANCH"]])
        if env_defined("STEAM_BRANCH_PASSWORD"):
            steamcmd.extend(["-betapassword", os.environ["STEAM_BRANCH_PASSWORD"]])
        steamcmd.extend(["validate"])
        if env_defined("STEAM_ADDITIONAL_DEPOT"):
            for depot in os.environ["STEAM_ADDITIONAL_DEPOT"].split("|"):
                depot_parts = depot.split(",")
                steamcmd.extend(
                    ["+download_depot", "233780", depot_parts[0], depot_parts[1]]
                )
        res = workshop.run_steamcmd(steamcmd)
        if res != 0:
            print(f"\n[!] FATAL: SteamCMD server installation exited with code {res}", flush=True)
            print("[!] Check STEAM_USER, STEAM_PASSWORD, and STEAM_GUARD_CODE in Startup variables.", flush=True)
            sys.exit(1)
    else:
        print(f"Arma 3 server binary '{raw_bin_check}' already present. Skipping base server install.", flush=True)

if env_defined("STEAM_ADDITIONAL_DEPOT"):
    for depot in os.environ["STEAM_ADDITIONAL_DEPOT"].split("|"):
        depot_parts = depot.split(",")
        depot_dir = f"/steamcmd/linux32/steamapps/content/app_233780/depot_{depot_parts[0]}/"
        if os.path.isdir(depot_dir):
            for file in os.listdir(depot_dir):
                shutil.copytree(depot_dir + file, ARMA_DIR, dirs_exist_ok=True)
                print(f"Moved {file} to {ARMA_DIR}", flush=True)

# Mods
mods = []

if os.environ.get("MODS_PRESET", "") != "":
    mods.extend(workshop.preset(os.environ["MODS_PRESET"]))

if os.environ.get("MODS_LOCAL", "true") == "true" and os.path.exists(os.path.join(ARMA_DIR, "mods")):
    # relative, like servermods below: the Linux server does not load a mod given as an absolute path
    mods.extend(local.mods("mods"))

binary = os.environ.get("ARMA_BINARY", "./arma3server_x64")
raw_bin = binary.strip()
if not os.path.exists(raw_bin):
    print("\n=======================================================", flush=True)
    print(f"FATAL ERROR: Arma 3 server binary '{raw_bin}' not found in {ARMA_DIR}!", flush=True)
    print("Verify STEAM_USER, STEAM_PASSWORD, and STEAM_GUARD_CODE in Startup variables.", flush=True)
    print("=======================================================\n", flush=True)
    sys.exit(1)

arma_params = os.environ.get("ARMA_PARAMS", f"-cfg={ARMA_DIR}/configs/basic.cfg -autoInit -enableHT")
arma_params = arma_params.replace("/arma3/", f"{ARMA_DIR}/")

launch = "{} -limitFPS={} -world={} {} {}".format(
    binary,
    os.environ.get("ARMA_LIMITFPS", "60"),
    os.environ.get("ARMA_WORLD", "empty"),
    arma_params,
    mod_param("mod", mods),
)

if os.environ.get("ARMA_CDLC", "") != "":
    for cdlc in os.environ["ARMA_CDLC"].split(";"):
        launch += " -mod={}".format(cdlc)

clients = int(os.environ.get("HEADLESS_CLIENTS", "3"))
print("Headless Clients:", clients, flush=True)

# Render the server config to /tmp, filling secrets from the environment
with open(os.path.join(ARMA_DIR, "configs", CONFIG_FILE)) as config:
    data = config.read()
for secret in ["ARMA_PASSWORD", "ARMA_PASSWORD_ADMIN", "ARMA_PASSWORD_COMMAND"]:
    data = data.replace("${" + secret + "}", os.environ.get(secret, ""))

regex = r"(.+?)(?:\s+)?=(?:\s+)?(.+?)(?:$|\/|;)"
config_values = {}
for match in re.finditer(regex, data, re.MULTILINE):
    config_values[match.group(1).lower()] = match.group(2)

if clients != 0:
    if "headlessclients[]" not in config_values:
        data += '\nheadlessclients[] = {"127.0.0.1"};\n'
    if "localclient[]" not in config_values:
        data += '\nlocalclient[] = {"127.0.0.1"};\n'

with open("/tmp/arma3.cfg", "w") as tmp_config:
    tmp_config.write(data)
launch += ' -config="/tmp/arma3.cfg"'

arma_profile = os.environ.get("ARMA_PROFILE", "antistasi_server")

if clients != 0:
    client_launch = launch
    client_launch += " -client -connect=127.0.0.1 -port={}".format(PORT)
    hc_password = ""
    if "password" in config_values:
        hc_password = " -password={}".format(config_values["password"])

    for i in range(0, clients):
        raw_pattern = os.environ.get("HEADLESS_CLIENTS_PROFILE", "$profile-hc-$i")
        if "$" not in raw_pattern:
            raw_pattern = "$profile-hc-$i"
        hc_template = Template(raw_pattern)
        hc_name = hc_template.substitute(profile=arma_profile, i=i, ii=i + 1)

        hc_args = ' -name="{}" -profiles="{}/configs/profiles/{}"'.format(
            hc_name, ARMA_DIR, hc_name
        )
        print("LAUNCHING ARMA CLIENT {} WITH".format(i), client_launch + hc_args, flush=True)
        # Staggered: three HCs connecting in the same second raced on Arma3.cfg and the server handshake.
        # The first waits too: it loads as fast as the server, and one that connects before the mission has
        # started is dropped ("Error verifying client data") and can hang for ten minutes.
        subprocess.Popen(
            "sleep {}; while true; do {}; echo \"HC {} exited with code $?, relaunching in 15s\"; sleep 15; done".format(
                45 + i * 30, client_launch + hc_password + hc_args, i
            ),
            shell=True,
        )

launch += ' -port={} -name="{}" -profiles="{}/configs/profiles"'.format(
    PORT, arma_profile, ARMA_DIR
)

servermods_dir = os.path.join(ARMA_DIR, "servermods")
if os.path.exists(servermods_dir):
    launch += mod_param("serverMod", local.mods("servermods"))

# The campaign is one file that the server overwrites: keep the last 30 versions it was started from
local.archive_safely(os.path.join(ARMA_DIR, "configs/profiles/home", arma_profile, f"{arma_profile}.vars.Arma3Profile"),
                     os.path.join(ARMA_DIR, "configs/backups"), 30)

print("LAUNCHING ARMA SERVER WITH", launch, flush=True)
# OVERLORD follows the server's console from the shared folder (one file per run: the last one is arma.log.1,
# the last 40 are in logs/).
# tee -i: on ^C the server must be able to log its shutdown.
if os.access("/gm_spool", os.W_OK):
    log = "/gm_spool/arma.log"
    if os.path.exists(log):
        local.archive_safely(log, "/gm_spool/logs", 40)
        os.replace(log, log + ".1")
    launch = shlex.join(["bash", "-o", "pipefail", "-c", f"{launch} 2>&1 | tee -i {log}"])

exit_code = os.system(launch)
sys.exit(exit_code >> 8 if exit_code != 0 else 0)
