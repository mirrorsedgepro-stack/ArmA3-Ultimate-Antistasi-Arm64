# x86_64 userland that FEX-Emu runs launch.py, SteamCMD, the server and the
# HCs in. Building this stage on an ARM64 host needs amd64 binfmt emulation.
FROM --platform=linux/amd64 debian:trixie-slim AS x86-rootfs
RUN dpkg --add-architecture i386 && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        python3 \
        procps \
        curl \
        ca-certificates \
        libgcc-s1 \
        libc6:i386 \
        lib32gcc-s1 \
        lib32stdc++6 && \
    rm -rf /var/lib/apt/lists/*
RUN mkdir -p /steamcmd && \
    curl -fsSL https://steamcdn-a.akamaihd.net/client/installer/steamcmd_linux.tar.gz | tar -xz -C /steamcmd

# ARM64 host side: FEX-Emu emulates the whole x86 userland (real x86 glibc),
# unlike Box64, whose partial makecontext/swapcontext emulation deadlocks
# Arma's script fibers when Antistasi starts a new campaign.
FROM ubuntu:24.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        software-properties-common \
        gpg-agent \
        ca-certificates \
        iproute2 \
        jq \
        tini && \
    add-apt-repository -y ppa:fex-emu/fex && \
    apt-get update && \
    apt-get install -y --no-install-recommends fex-emu-armv8.4 && \
    apt-get purge -y software-properties-common gpg-agent && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/* && \
    rm -f /etc/machine-id /var/lib/dbus/machine-id

# FEX resolves guest paths in the RootFS first and falls back to the host, so
# drop everything that must come from the container or its volumes instead
COPY --from=x86-rootfs / /opt/x86-rootfs
RUN mv /opt/x86-rootfs/steamcmd /steamcmd && \
    rm -rf /opt/x86-rootfs/etc/resolv.conf /opt/x86-rootfs/etc/hosts /opt/x86-rootfs/etc/hostname \
           /opt/x86-rootfs/root /opt/x86-rootfs/tmp /opt/x86-rootfs/home && \
    groupadd -g 988 -o container && \
    useradd -m -d /home/container -u 988 -g 988 -o -s /bin/bash container && \
    chown -R 988:988 /steamcmd
# Arma looks itself up with getpwuid() in the RootFS's passwd and segfaults at start if it isn't there
RUN echo "container:x:988:988::/home/container:/bin/bash" >> /opt/x86-rootfs/etc/passwd && \
    echo "container:x:988:" >> /opt/x86-rootfs/etc/group

COPY container_src/ /opt/arma3/
COPY default_configs/ /opt/arma3/default_configs/
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh && chmod -R a+rX /opt/arma3

USER container
ENV USER=container \
    HOME=/home/container \
    ARMA_DIR=/home/container \
    FEX_ROOTFS=/opt/x86-rootfs \
    ARMA_BINARY=./arma3server_x64 \
    ARMA_CONFIG=main.cfg \
    ARMA_PARAMS="-cfg=/home/container/configs/basic.cfg -autoInit -enableHT" \
    ARMA_PROFILE=antistasi_server \
    ARMA_WORLD=empty \
    ARMA_LIMITFPS=60 \
    ARMA_CDLC="" \
    HEADLESS_CLIENTS=3 \
    HEADLESS_CLIENTS_PROFILE="\$profile-hc-\$i" \
    PORT=2302 \
    STEAM_BRANCH=public \
    STEAM_BRANCH_PASSWORD="" \
    STEAM_ADDITIONAL_DEPOT="" \
    MODS_LOCAL=true \
    MODS_PRESET=/home/container/configs/preset.html \
    SKIP_INSTALL=false \
    A3GM_SPOOL=/gm_spool

RUN FEX /usr/bin/python3 -c "import os, pwd; assert pwd.getpwuid(os.getuid()).pw_name == 'container'"

# Pre-update SteamCMD in the image so first boot doesn't hit bootstrapper loops or expire 30s 2FA codes
RUN FEX /steamcmd/steamcmd.sh +quit && rm -rf /home/container/Steam /home/container/.steam

WORKDIR /home/container

ENTRYPOINT ["/usr/bin/tini", "-g", "--", "/entrypoint.sh"]
