#!/bin/bash
# setup_tailscale.sh - Sur chaque machine
set -e

# Installer Tailscale si pas présent
if ! command -v tailscale &> /dev/null; then
    curl -fsSL https://tailscale.com/install.sh | sh
fi

# Connecter au tailnet
sudo tailscale up

echo "Connecté à Tailscale"
echo "IP : $(tailscale ip -4)"
