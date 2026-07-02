#!/bin/bash
# setup_vm2_wazuh.sh - Sur VM Ubuntu sur ASUS
set -e
echo "=== Installation VM Wazuh Manager ==="

curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | sudo apt-key add -
echo "deb https://packages.wazuh.com/4.x/apt/ stable main" | sudo tee /etc/apt/sources.list.d/wazuh.list
sudo apt update && sudo apt install -y wazuh-manager
sudo systemctl enable wazuh-manager && sudo systemctl start wazuh-manager

echo "API Wazuh : https://$(hostname -I | awk '{print $1}'):55000"
echo "Mot de passe API :"
sudo /var/ossec/bin/wazuh-passwords-tool -u wazuh-wui
