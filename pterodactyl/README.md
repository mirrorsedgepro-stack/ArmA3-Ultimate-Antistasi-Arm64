# The live server (Pterodactyl)

Since 2026-11-30 the server runs as a Pterodactyl server, not from the `docker-compose.yml` in the root. This
folder holds its image and egg. The live `main.cfg`, `basic.cfg` and `preset.html` are the ones in `configs/`.

```bash
cp -r configs pterodactyl/default_configs      # the image seeds a new server's configs from these
docker build -t pterodactyl-arma3-antistasi-arm64:1 pterodactyl
docker build -t pterodactyl-arma3-antistasi-arm64-installer:1 -f pterodactyl/Dockerfile.installer pterodactyl
python3 pterodactyl/test_workshop.py           # download retry logic, with SteamCMD stubbed
python3 pterodactyl/test_local.py              # copies of logs and saves
```

Building needs amd64 emulation (`scripts/setup_binfmt.sh`). Import `egg-arma3-antistasi-arm64.json` in the panel,
then set the Steam login and the server passwords as Startup variables. Clear `STEAM_GUARD_CODE` after the first login.

In the server's files, beside what the image downloads:

| Path | What | Source |
|---|---|---|
| `servermods/@a3gm` | Game Master bridge | `services/gm_bridge` |
| `servermods/@a3kf` | kill feed and map feed | `services/killfeed` |
| `servermods/@chr_poi` | server-only map addon | not in this repository |
| `mods/@chr_continued` | Chernarus Redux Continued v0.6.0 | its own repository |
| `mpmissions/Antistasi_chernarusredux.chernarusredux.pbo` | the mission | not in this repository |

If a shared folder is mounted at `/gm_spool`, the launcher writes the console to `/gm_spool/arma.log` and the
bridge reads commands from `/gm_spool/inbox`. The last run's log is `arma.log.1`; the last 40 runs are in
`/gm_spool/logs/<end of the run, UTC>-arma.log`.

At each start the launcher also copies the campaign save to `configs/backups/` (last 30, named after the time the
save was written, UTC). To go back: stop the server and copy one over
`configs/profiles/home/<profile>/<profile>.vars.Arma3Profile`. The night count and bridge settings are in the same file.
