#!/bin/bash
# setup_lenovo_kali.sh
set -e

echo "=== Installation complète sur Lenovo Kali ==="

# 1. Mise à jour
sudo apt update && sudo apt upgrade -y

# 2. Dépendances Python
sudo apt install -y python3 python3-pip python3-venv python3-dev

# 3. Dépendances système
sudo apt install -y redis-server postgresql postgresql-client \
                    nodejs npm docker.io docker-compose

# 4. Outils Kali (vérification)
sudo apt install -y nmap whatweb curl openssl gobuster sqlmap nikto hydra \
                    tor proxychains netcat-openbsd wafw00f dirb dirsearch

# 5. Configurer PostgreSQL
sudo -u postgres psql -c "CREATE DATABASE pfe_platform;"
sudo -u postgres psql -c "CREATE USER pfe_user WITH PASSWORD 'pfe_pass';"
sudo -u postgres psql -c "ALTER ROLE pfe_user SET client_encoding TO 'utf8';"
sudo -u postgres psql -c "ALTER ROLE pfe_user SET default_transaction_isolation TO 'read committed';"
sudo -u postgres psql -c "ALTER ROLE pfe_user SET timezone TO 'UTC';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE pfe_platform TO pfe_user;"

# 6. Démarrer services
sudo systemctl enable redis-server && sudo systemctl start redis-server
sudo systemctl enable postgresql && sudo systemctl start postgresql
sudo systemctl enable docker && sudo systemctl start docker
sudo usermod -aG docker $USER

# 7. Configurer proxychains
sudo tee /etc/proxychains.conf << 'EOF'
strict_chain
tcp_read_time_out 15000
tcp_connect_time_out 8000
[ProxyList]
socks5 127.0.0.1 9050
EOF

# 8. Démarrer Tor
sudo systemctl enable tor && sudo systemctl start tor

# 9. Structure du projet
mkdir -p /opt/pfe-platform
cd /opt/pfe-platform
python3 -m venv venv

# 10. Installation Tailscale (si pas déjà fait)
if ! command -v tailscale &> /dev/null; then
    curl -fsSL https://tailscale.com/install.sh | sh
    sudo tailscale up
fi

echo "====================================="
echo "=== Installation terminée ! ==="
echo "IP Kali : $(hostname -I | awk '{print $1}')"
echo "IP Tailscale : $(tailscale ip -4 2>/dev/null || echo 'Non connecté')"
echo ""
echo "Étapes suivantes :"
echo "1. source /opt/pfe-platform/venv/bin/activate"
echo "2. Copier les fichiers du projet dans /opt/pfe-platform/"
echo "3. cd backend && pip install -r requirements.txt"
echo "4. cd ../frontend && npm install"
echo "5. cd ../backend && python manage.py migrate"
echo "6. python manage.py runserver 0.0.0.0:8000"
