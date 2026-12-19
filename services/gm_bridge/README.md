# Game Master bridge (A3GM)

The server addon `@a3gm` that runs on the live server: Game Master commands, night events and night scaling,
the weather cycle, day/night pace, campaign auto-load, arsenal unlocks and support flights.

This folder is a copy. The source is the `bridge/` folder of
[ArmA3-AI-Test-Server](https://github.com/mirrorsedgepro-stack/ArmA3-AI-Test-Server) (copied at `6c78928`), with
the commands in its [docs/BRIDGE.md](https://github.com/mirrorsedgepro-stack/ArmA3-AI-Test-Server/blob/main/docs/BRIDGE.md).
Change it there, then copy it here. `a3gm_x64.so` is the compiled `a3gm.c` the server loads.

```bash
python3 services/gm_bridge/build.py a3gm.pbo   # goes to servermods/@a3gm/addons/
cp services/gm_bridge/a3gm_x64.so servermods/@a3gm/
```

`tests/` needs the test bed in that repository.
