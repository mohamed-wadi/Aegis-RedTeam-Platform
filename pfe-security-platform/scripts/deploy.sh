#!/bin/bash
# deploy.sh - Déploiement complet sur la machine Kali
set -e

echo "=== Déploiement de la plateforme de sécurité ==="

# Se positionner dans le dossier racine
cd "$(dirname "$0")/.."

# Activer l'environnement virtuel
if [ -d "backend/venv" ]; then
    source backend/venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Création de l'environnement virtuel Python..."
    python3 -m venv venv
    source venv/bin/activate
fi

# Installer les dépendances Python
echo "Installation des dépendances Python..."
pip install --upgrade pip
pip install -r backend/requirements.txt

# Installer les dépendances Node.js et build le frontend
echo "Build du frontend React..."
cd frontend
if [ -d "node_modules" ]; then
    npm run build
else
    npm install
    npm run build
fi
cd ..

# Migrations Django
echo "Application des migrations Django..."
cd backend
python manage.py makemigrations authentication targets discovery audit exploitation stealth red_team wazuh_integration reporting action_log
python manage.py migrate

# Collecter les fichiers statiques
python manage.py collectstatic --noinput

echo "=== Déploiement terminé ==="
echo "Pour démarrer la plateforme :"
echo "1. Lancez Redis et PostgreSQL (géré par systemctl)"
echo "2. Lancez le serveur Django Channels : daphne -b 0.0.0.0 -p 8000 config.asgi:application"
echo "3. Lancez le worker Celery : celery -A config worker --loglevel=info"
echo "4. Lancez le planificateur Celery Beat : celery -A config beat --loglevel=info"
echo "5. Servez le frontend buildé dans /frontend/dist via Nginx sur le port 8"
