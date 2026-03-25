#!/bin/bash
# Cloud VM Deployment Script for Platinum Tier AI Employee
# Deploys all required services on Oracle/AWS Free Tier VM

set -e  # Exit on error

echo "========================================="
echo "Platinum Tier AI Employee - Cloud VM Setup"
echo "========================================="

# Configuration
VAULT_PATH="${VAULT_PATH:-/home/ubuntu/AI_Employee_Vault}"
ODOO_VERSION="${ODOO_VERSION:-19.0}"
DOMAIN="${DOMAIN:-}"  # Optional: Your domain for HTTPS
EMAIL="${EMAIL:-your-email@example.com}"  # For Let's Encrypt

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    log_error "Please do not run this script as root"
    exit 1
fi

# Step 1: Update system
log_info "Step 1: Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Step 2: Install Python 3.13
log_info "Step 2: Installing Python 3.13..."
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.13 python3.13-venv python3.13-dev python3-pip

# Step 3: Install Node.js 24
log_info "Step 3: Installing Node.js 24..."
curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash -
sudo apt install -y nodejs

# Step 4: Install Git
log_info "Step 4: Installing Git..."
sudo apt install -y git

# Step 5: Install Docker
log_info "Step 5: Installing Docker..."
sudo apt install -y docker.io
sudo usermod -aG docker $USER

# Step 6: Install Nginx
log_info "Step 6: Installing Nginx..."
sudo apt install -y nginx

# Step 7: Clone repository
log_info "Step 7: Cloning AI Employee repository..."
read -p "Enter your GitHub repository URL: " REPO_URL

cd ~
if [ -d "Platinum" ]; then
    log_warn "Platinum directory already exists, pulling latest changes..."
    cd Platinum
    git pull
else
    git clone $REPO_URL Platinum
    cd Platinum
fi

# Step 8: Create Python virtual environment
log_info "Step 8: Setting up Python virtual environment..."
python3.13 -m venv .venv
source .venv/bin/activate

# Step 9: Install Python dependencies
log_info "Step 9: Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Step 10: Setup Odoo
log_info "Step 10: Setting up Odoo ${ODOO_VERSION}..."
read -p "Enter Odoo admin password: " -s ODOO_PASSWORD
echo

docker run -d \
    --name odoo \
    -p 8069:8069 \
    -e ODOO_DB=odoo \
    -e ODOO_ADMIN_PASSWORD=$ODOO_PASSWORD \
    -v odoo-data:/var/lib/odoo \
    -v odoo-config:/etc/odoo \
    --restart unless-stopped \
    odoo:${ODOO_VERSION}

# Wait for Odoo to start
log_info "Waiting for Odoo to start..."
sleep 30

# Step 11: Configure Nginx for Odoo (Optional: with HTTPS)
log_info "Step 11: Configuring Nginx..."

if [ -n "$DOMAIN" ]; then
    # Configure with HTTPS
    log_info "Setting up HTTPS with Let's Encrypt..."
    
    # Install Certbot
    sudo apt install -y certbot python3-certbot-nginx
    
    # Create Nginx config
    sudo tee /etc/nginx/sites-available/odoo > /dev/null <<EOF
server {
    listen 80;
    server_name $DOMAIN;

    location / {
        proxy_pass http://localhost:8069;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
    
    sudo ln -s /etc/nginx/sites-available/odoo /etc/nginx/sites-enabled/
    sudo nginx -t
    sudo systemctl restart nginx
    
    # Get SSL certificate
    sudo certbot --nginx -d $DOMAIN --non-interactive --agree-tos --email $EMAIL
    
    log_info "Odoo will be available at: https://$DOMAIN"
else
    # Configure without HTTPS (HTTP only)
    sudo tee /etc/nginx/sites-available/odoo > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://localhost:8069;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
    
    sudo ln -s /etc/nginx/sites-available/odoo /etc/nginx/sites-enabled/
    sudo nginx -t
    sudo systemctl restart nginx
    
    log_warn "Odoo is running on HTTP only. Set DOMAIN variable for HTTPS."
fi

# Step 12: Setup Git sync for vault
log_info "Step 12: Setting up Git sync for vault..."

cd $VAULT_PATH 2>/dev/null || {
    log_warn "Vault directory does not exist. Creating..."
    mkdir -p $VAULT_PATH
    cd $VAULT_PATH
    git init
}

# Configure Git
git config user.name "Cloud Agent"
git config user.email "cloud@ai-employee.local"

# Create .gitignore
cat > .gitignore <<EOF
# Secrets - NEVER commit these
.env
*_credentials.json
*_token.json
*_config.json
*.key
*.pem

# Session files
whatsapp_session/
linkedin_session/
browser_session/

# Banking
banking_*/
payment_*/

# Logs
Logs/*.log
Logs/*.log.*

# OS files
.DS_Store
Thumbs.db

# Editor files
.vscode/
.idea/
*.swp
*.swo
EOF

# Step 13: Setup auto-sync cron job
log_info "Step 13: Setting up auto-sync cron job..."

cat > /tmp/auto-push-vault.sh <<'CRON_SCRIPT'
#!/bin/bash
cd /home/ubuntu/AI_Employee_Vault
git add .
git commit -m "Cloud Agent: Auto-sync $(date)"
git push origin main
CRON_SCRIPT

chmod +x /tmp/auto-push-vault.sh
sudo cp /tmp/auto-push-vault.sh /usr/local/bin/auto-push-vault.sh

# Add to crontab (every 5 minutes)
(crontab -l 2>/dev/null; echo "*/5 * * * * /usr/local/bin/auto-push-vault.sh") | crontab -

# Step 14: Create systemd service for Cloud Agent
log_info "Step 14: Creating systemd service for Cloud Agent..."

sudo tee /etc/systemd/system/cloud-agent.service > /dev/null <<EOF
[Unit]
Description=AI Employee Cloud Agent
After=network.target docker.service

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/Platinum
Environment="PATH=/home/ubuntu/Platinum/.venv/bin"
ExecStart=/home/ubuntu/Platinum/.venv/bin/python /home/ubuntu/Platinum/cloud_agent.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo tee /etc/systemd/system/vault-sync.service > /dev/null <<EOF
[Unit]
Description=AI Employee Vault Sync
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/Platinum
Environment="PATH=/home/ubuntu/Platinum/.venv/bin"
Environment="AGENT_TYPE=cloud"
Environment="SYNC_METHOD=git"
ExecStart=/home/ubuntu/Platinum/.venv/bin/python /home/ubuntu/Platinum/vault_sync.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo tee /etc/systemd/system/health-monitor.service > /dev/null <<EOF
[Unit]
Description=AI Employee Health Monitor
After=network.target docker.service

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/Platinum
Environment="PATH=/home/ubuntu/Platinum/.venv/bin"
ExecStart=/home/ubuntu/Platinum/.venv/bin/python /home/ubuntu/Platinum/health_monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd and start services
sudo systemctl daemon-reload
sudo systemctl enable cloud-agent
sudo systemctl enable vault-sync
sudo systemctl enable health-monitor
sudo systemctl start cloud-agent
sudo systemctl start vault-sync
sudo systemctl start health-monitor

# Step 15: Setup firewall (UFW)
log_info "Step 15: Configuring firewall..."

sudo apt install -y ufw
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw --force enable

# Step 16: Final configuration
log_info "Step 16: Final configuration..."

# Copy configuration templates
cp cloud_agent_config.yaml.example cloud_agent_config.yaml 2>/dev/null || true

# Create environment file
cat > .env <<EOF
# Cloud VM Environment Variables
AGENT_TYPE=cloud
SYNC_METHOD=git
GIT_REMOTE=origin
GIT_BRANCH=main

# Odoo Configuration
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_ADMIN_PASSWORD=$ODOO_PASSWORD

# API Keys (Add your keys)
GEMINI_API_KEY=your_gemini_api_key_here
EOF

chmod 600 .env

# Step 17: Display summary
log_info "========================================="
log_info "Deployment Complete!"
log_info "========================================="
echo ""
echo "Services Status:"
echo "  - Cloud Agent: $(systemctl is-active cloud-agent)"
echo "  - Vault Sync: $(systemctl is-active vault-sync)"
echo "  - Health Monitor: $(systemctl is-active health-monitor)"
echo "  - Odoo: $(docker inspect -f '{{.State.Status}}' odoo)"
echo "  - Nginx: $(systemctl is-active nginx)"
echo ""

if [ -n "$DOMAIN" ]; then
    echo "Odoo URL: https://$DOMAIN"
else
    echo "Odoo URL: http://$(curl -s ifconfig.me):8069"
fi

echo ""
echo "Vault Path: $VAULT_PATH"
echo "Repository: /home/ubuntu/Platinum"
echo ""
echo "Next Steps:"
echo "  1. Update .env with your API keys"
echo "  2. Configure Local Agent to sync with this vault"
echo "  3. Test the Platinum demo flow"
echo ""
log_info "Deployment successful!"
