#!/bin/bash
# setup_vm1_target.sh - Sur VM Ubuntu sur ASUS
set -e
echo "=== Installation VM Cible - Juice Shop ==="

# Docker
sudo apt update && sudo apt install -y docker.io docker-compose
sudo systemctl enable docker && sudo systemctl start docker

# Juice Shop
sudo docker run -d --name juice-shop -p 3000:3000 --restart unless-stopped bkimminich/juice-shop

# Wazuh Agent
WAZUH_MANAGER_IP="192.168.122.30"
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | sudo apt-key add -
echo "deb https://packages.wazuh.com/4.x/apt/ stable main" | sudo tee /etc/apt/sources.list.d/wazuh.list
sudo apt update && sudo apt install -y wazuh-agent
sudo sed -i "s/MANAGER_IP=.*/MANAGER_IP=$WAZUH_MANAGER_IP/" /var/ossec/etc/ossec.conf
sudo systemctl enable wazuh-agent && sudo systemctl start wazuh-agent

echo "Juice Shop : http://$(hostname -I | awk '{print $1}'):3000"
