# edit deployconf before start!

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"
CONF="$SCRIPT_DIR/deploy.conf"

say()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
ok()   { printf '\033[1;32m    ✓ %s\033[0m\n' "$*"; }
die()  { printf '\033[1;31m✗ %s\033[0m\n' "$*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || die "Запусти через sudo: sudo bash deploy/deploy.sh"
[ -f "$CONF" ] || die "Не найден $CONF"
source "$CONF"

[ -n "${DOMAIN_OR_IP:-}" ] || die "edit DOMAIN_OR_IP in deploy.conf!"
APP_DIR="${APP_DIR:-/opt/psychologix}"
DB_NAME="${DB_NAME:-psychologix}"
DB_USER="${DB_USER:-psychologix}"
GUNICORN_WORKERS="${GUNICORN_WORKERS:-3}"
USE_HTTPS="${USE_HTTPS:-false}"

if [ "$USE_HTTPS" = "true" ]; then
	[ -n "${CERTBOT_EMAIL:-}" ] || die "USE_HTTPS=true need CERTBOT_EMAIL in deploy.conf!"
	[[ "$DOMAIN_OR_IP" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] && die "HTTPS needs domain!"
	SCHEME="https"
else
	SCHEME="http"
fi

env_get() { [ -f "$2" ] && grep -E "^$1=" "$2" | head -1 | cut -d= -f2- || true; }
EXISTING_ENV="$APP_DIR/backend/.env"

if [ -z "${DB_PASSWORD:-}" ]; then
	DB_PASSWORD="$(env_get DB_PASSWORD "$EXISTING_ENV")"
	[ -z "$DB_PASSWORD" ] && DB_PASSWORD="$(openssl rand -hex 16)"
fi
if [ -z "${DJANGO_SECRET_KEY:-}" ]; then
	DJANGO_SECRET_KEY="$(env_get SECRET_KEY "$EXISTING_ENV")"
	[ -z "$DJANGO_SECRET_KEY" ] && DJANGO_SECRET_KEY="$(openssl rand -hex 32)"
fi

say "app pkgs inst"
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y \
	python3 python3-venv python3-dev \
	build-essential pkg-config default-libmysqlclient-dev \
	mariadb-server \
	nginx \
	curl ca-certificates gnupg rsync openssl git
ok "apt pkgs ready"

# Ставим Node через NodeSource, если нет node ≥20 ЛИБО нет npm
# (в Debian nodejs и npm — разные пакеты; NodeSource ставит npm вместе с nodejs).
need_node=0
if ! command -v node >/dev/null 2>&1; then
	need_node=1
elif [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 20 ]; then
	need_node=1
elif ! command -v npm >/dev/null 2>&1; then
	need_node=1
fi
if [ "$need_node" -eq 1 ]; then
	say "node inst"
	curl -fsSL https://deb.nodesource.com/setup_22.x | bash -
	apt-get install -y nodejs
fi
command -v npm >/dev/null 2>&1 || die "npm не установился — проверь Node вручную"
ok "node $(node -v), npm $(npm -v)"

if [ "$(readlink -f "$REPO_ROOT")" != "$(readlink -f "$APP_DIR")" ]; then
	say "copy proj to $APP_DIR"
	mkdir -p "$APP_DIR"
	rsync -a \
		--exclude '.git' --exclude '.venv' --exclude 'node_modules' \
		--exclude 'frontend/build' --exclude 'backend/staticfiles' \
		--exclude '__pycache__' --exclude '*.pyc' --exclude '.DS_Store' \
		"$REPO_ROOT"/ "$APP_DIR"/
	ok "proj copied"
fi

say "maria setup"
systemctl enable --now mariadb
mariadb <<SQL
CREATE DATABASE IF NOT EXISTS \`$DB_NAME\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '$DB_USER'@'localhost' IDENTIFIED BY '$DB_PASSWORD';
ALTER USER '$DB_USER'@'localhost' IDENTIFIED BY '$DB_PASSWORD';
CREATE USER IF NOT EXISTS '$DB_USER'@'127.0.0.1' IDENTIFIED BY '$DB_PASSWORD';
ALTER USER '$DB_USER'@'127.0.0.1' IDENTIFIED BY '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON \`$DB_NAME\`.* TO '$DB_USER'@'localhost';
GRANT ALL PRIVILEGES ON \`$DB_NAME\`.* TO '$DB_USER'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
ok "db $DB_NAME and user $DB_USER ready"

say "back setup"
cd "$APP_DIR/backend"
python3 -m venv .venv
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements.txt

cat > "$APP_DIR/backend/.env" <<EOF
DEBUG=False
SECRET_KEY=$DJANGO_SECRET_KEY
ALLOWED_HOSTS=$DOMAIN_OR_IP,localhost,127.0.0.1
USE_HTTPS=$USE_HTTPS
DJANGO_STATIC_URL=/django-static/
DB_NAME=$DB_NAME
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD
DB_HOST=127.0.0.1
DB_PORT=3306
FRONTEND_ORIGIN=$SCHEME://$DOMAIN_OR_IP
EOF
chmod 600 "$APP_DIR/backend/.env"

.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput
ok "migrate and clctstatic done"

say "front builkd"
cd "$APP_DIR/frontend"
if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi
npm run build
ok "front build in frontend/build"

chown -R www-data:www-data "$APP_DIR"

say "gunicorn systemd servicee"
cat > /etc/systemd/system/psychologix.service <<EOF
[Unit]
Description=Psychologix Gunicorn
After=network.target mariadb.service
Requires=mariadb.service

[Service]
User=www-data
Group=www-data
RuntimeDirectory=psychologix
WorkingDirectory=$APP_DIR/backend
ExecStart=$APP_DIR/backend/.venv/bin/gunicorn \\
	--workers $GUNICORN_WORKERS \\
	--bind unix:/run/psychologix/gunicorn.sock \\
	config.wsgi:application
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now psychologix
systemctl restart psychologix
ok "gunicorn ready"

say "nginx setup"
cat > /etc/nginx/sites-available/psychologix <<EOF
server {
	listen 80;
	listen [::]:80;
	server_name $DOMAIN_OR_IP;

	client_max_body_size 12M;
	root $APP_DIR/frontend/build;
	index 200.html;

	gzip on;
	gzip_types text/css application/javascript application/json image/svg+xml;

	location /api/ {
		proxy_pass http://unix:/run/psychologix/gunicorn.sock;
		proxy_set_header Host \$host;
		proxy_set_header X-Real-IP \$remote_addr;
		proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
		proxy_set_header X-Forwarded-Proto \$scheme;
		proxy_redirect off;
	}

	location /django-static/ {
		alias $APP_DIR/backend/staticfiles/;
		access_log off;
		expires 30d;
	}

	location /_app/ {
		expires 1y;
		add_header Cache-Control "public, immutable";
	}

	location / {
		try_files \$uri \$uri/ /200.html;
	}
}
EOF
ln -sf /etc/nginx/sites-available/psychologix /etc/nginx/sites-enabled/psychologix
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl reload nginx
ok "nginx ready"

if [ "$USE_HTTPS" = "true" ]; then
	say "https cert emission)"
	apt-get install -y certbot python3-certbot-nginx
	certbot --nginx -d "$DOMAIN_OR_IP" --non-interactive --agree-tos -m "$CERTBOT_EMAIL" --redirect
	systemctl restart psychologix
	ok "https ready"
fi

say "Ready"
echo "    site available on:   $SCHEME://$DOMAIN_OR_IP"
echo "    useful:"
echo "      journalctl -u psychologix -f      # back logs"
echo "      systemctl restart psychologix     # back restart"
echo "      secrets in $APP_DIR/backend/.env (chmod 600)"
