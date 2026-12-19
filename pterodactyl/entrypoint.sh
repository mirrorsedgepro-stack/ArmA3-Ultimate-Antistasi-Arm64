#!/bin/bash
cd /home/container || exit 1

export INTERNAL_IP
INTERNAL_IP=$(ip route get 1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}' | head -n1)
INTERNAL_IP=${INTERNAL_IP:-0.0.0.0}

MODIFIED_STARTUP=$(echo "${STARTUP}" | sed -e 's/{{/${/g' -e 's/}}/}/g')
printf "\033[1m\033[33mcontainer@pterodactyl~ \033[0m%s\n" "${MODIFIED_STARTUP}"

eval exec "${MODIFIED_STARTUP}"
