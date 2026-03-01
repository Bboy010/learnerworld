#!/bin/bash
# ═══════════════════════════════════════════
# Déploiement production — Hostinger VPS
# Usage: bash deploy.sh
# Prérequis: Ubuntu 22+, accès root
# ═══════════════════════════════════════════

set -e

DOMAIN="learnerworld.ci"
PROJECT_DIR="/var/www/learnerworld"
APP_USER="learnerworld"

echo "🚀 Déploiement Learnerworld sur $DOMAIN"

# ═══ 1. Paquets système ═══
echo "📦 Installation des paquets système..."
apt update -qq
apt install -y -qq python3 python3-venv python3-pip nginx certbot python3-certbot-nginx sqlite3 git

# ═══ 2. Utilisateur applicatif ═══
if ! id "$APP_USER" &>/dev/null; then
    useradd -m -s /bin/bash $APP_USER
    echo "✓ Utilisateur $APP_USER créé"
fi

# ═══ 3. Projet ═══
mkdir -p $PROJECT_DIR
cp -r . $PROJECT_DIR/
chown -R $APP_USER:$APP_USER $PROJECT_DIR
cd $PROJECT_DIR

# ═══ 4. Environnement Python ═══
echo "🐍 Configuration Python..."
sudo -u $APP_USER python3 -m venv venv
sudo -u $APP_USER venv/bin/pip install -r requirements.txt -q

# ═══ 5. Configuration .env production ═══
if [ ! -f ".env" ]; then
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")
    cat > .env << EOF
DJANGO_SECRET_KEY=$SECRET_KEY
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=$DOMAIN,www.$DOMAIN
EOF
    echo "📝 .env créé avec clé secrète générée"
fi

# ═══ 6. Base de données et fichiers statiques ═══
echo "🗃️  Migrations..."
sudo -u $APP_USER venv/bin/python manage.py makemigrations accounts courses quizzes payments blog
sudo -u $APP_USER venv/bin/python manage.py migrate
sudo -u $APP_USER venv/bin/python manage.py seed
sudo -u $APP_USER venv/bin/python manage.py collectstatic --noinput

# ═══ 7. Gunicorn (service systemd) ═══
echo "⚙️  Configuration Gunicorn..."
cat > /etc/systemd/system/learnerworld.service << EOF
[Unit]
Description=Learnerworld Gunicorn
After=network.target

[Service]
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$PROJECT_DIR
ExecStart=$PROJECT_DIR/venv/bin/gunicorn learnerworld.wsgi:application --bind 127.0.0.1:8000 --workers 3 --timeout 120
Restart=always
RestartSec=3
Environment="DJANGO_SETTINGS_MODULE=learnerworld.settings"
EnvironmentFile=$PROJECT_DIR/.env

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable learnerworld
systemctl restart learnerworld
echo "✓ Gunicorn actif"

# ═══ 8. Nginx ═══
echo "🌐 Configuration Nginx..."
cat > /etc/nginx/sites-available/learnerworld << EOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;

    client_max_body_size 50M;

    location /static/ {
        alias $PROJECT_DIR/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias $PROJECT_DIR/media/;
        expires 7d;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

ln -sf /etc/nginx/sites-available/learnerworld /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl restart nginx
echo "✓ Nginx actif"

# ═══ 9. SSL (Let's Encrypt) ═══
echo "🔒 Installation SSL..."
certbot --nginx -d $DOMAIN -d www.$DOMAIN --non-interactive --agree-tos --email admin@$DOMAIN 2>/dev/null || echo "⚠️  SSL: configurez votre DNS d'abord, puis relancez: certbot --nginx -d $DOMAIN"

echo ""
echo "═══════════════════════════════════════════"
echo "✅ Déploiement terminé !"
echo "═══════════════════════════════════════════"
echo ""
echo "🔗 https://$DOMAIN"
echo "🔗 https://$DOMAIN/admin"
echo ""
echo "📋 Commandes utiles :"
echo "   systemctl status learnerworld    # Statut du service"
echo "   systemctl restart learnerworld   # Redémarrer"
echo "   journalctl -u learnerworld -f    # Voir les logs"
echo ""
