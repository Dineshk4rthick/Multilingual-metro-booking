# 🚀 AWS Deployment Guide - Metro Booking WhatsApp System

Complete guide to deploy the Metro Booking System on AWS with Twilio WhatsApp integration.

## Architecture Overview

```
WhatsApp User → Twilio → AWS EC2 (Flask Webhook) → Sarvam AI (STT)
                         [ap-south-2 Hyderabad]
                                ↓
                         DynamoDB (Bookings) [us-east-1]
                                ↓
                         S3 (QR Codes) [us-east-1] → WhatsApp User
```

**Region Configuration:**
- EC2 Instance: `ap-south-2` (Asia Pacific - Hyderabad)
- S3 Bucket: `us-east-1` (US East - N. Virginia)
- DynamoDB Table: `us-east-1` (US East - N. Virginia)

---

## Prerequisites

- AWS Account with billing enabled
- Twilio Account with WhatsApp enabled
- Sarvam AI API Key
- Domain name (optional but recommended for HTTPS)

**Note:** This guide uses Ubuntu Pro which includes extended security support. It works perfectly for this project.

---

## Part 1: AWS Infrastructure Setup

### Step 1: Create IAM User for Application

1. Go to **AWS Console** → **IAM** → **Users** → **Create user**
2. User name: `metro-booking-app`
3. Select: **Attach policies directly**
4. Add these policies:
   - `AmazonS3FullAccess`
   - `AmazonDynamoDBFullAccess`
5. Click **Create user**
6. Go to user → **Security credentials** → **Create access key**
7. Select: **Application running outside AWS**
8. **Save the Access Key ID and Secret Access Key** (you'll need these later)

### Step 2: Create S3 Bucket for QR Codes

1. Go to **S3** → **Create bucket**
2. Bucket name: `metro-booking-qr-codes` (must be globally unique, use your own unique name)
3. Region: **us-east-1** (US East - N. Virginia)
4. Uncheck "Block all public access" (we need public URLs for QR codes)
5. Acknowledge the warning
6. Click **Create bucket**

**Configure bucket for public read:**
1. Click on your bucket → **Permissions** → **Bucket Policy**
2. Add this policy (replace `YOUR-BUCKET-NAME`):

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::YOUR-BUCKET-NAME/*"
        }
    ]
}
```

3. Click **Save**

### Step 3: Create DynamoDB Table

**Important:** Make sure you're in the **us-east-1** region before creating the table.

1. Go to **DynamoDB** → **Tables** → **Create table**
2. Table name: `metro_bookings`
3. Partition key: `token` (String)
4. Leave other settings as default
5. Click **Create table**

**Add a secondary index for queries:**
1. Click on table → **Indexes** → **Create index**
2. Partition key: `from_station` (String)
3. Sort key: `timestamp` (String)
4. Index name: `station-timestamp-index`
5. Click **Create index**

### Step 4: Launch EC2 Instance

**Important:** Make sure you're in the **ap-south-2 (Hyderabad)** region before launching.

1. Go to **EC2** → **Instances** → **Launch instances**

2. **Name:** `metro-booking-server`

3. **AMI:** Ubuntu Pro 22.04 LTS (or Ubuntu Server 22.04 LTS if available)
   - Ubuntu Pro includes extended security support and works perfectly for this project

4. **Instance type:** `t4g.small` (recommended)
   - vCPUs: 2
   - Memory: 2 GB
   - Network: Up to 5 Gigabit
   - Cost: ~$0.0147/hour (~$10.58/month)
   - ARM-based (Graviton2) - efficient and cost-effective

5. **Key pair:**
   - Click **Create new key pair**
   - Name: `metro-booking-key`
   - Type: RSA
   - Format: `.pem` (for SSH)
   - Download and save securely

6. **Network settings:**
   - Click **Edit**
   - Auto-assign public IP: **Enable**
   - Firewall (security group): **Create security group**
   - Security group name: `metro-booking-sg`
   - Add these rules:
     - **SSH**: Port 22, Source: My IP (for your IP only)
     - **HTTP**: Port 80, Source: Anywhere (0.0.0.0/0)
     - **HTTPS**: Port 443, Source: Anywhere (0.0.0.0/0)
     - **Custom TCP**: Port 5000, Source: Anywhere (0.0.0.0/0) - temporary for testing

7. **Storage:** 8 GB gp3 (default is fine)

8. Click **Launch instance**

9. **Note down the Public IPv4 address** from the instance details

---

## Part 2: Server Configuration

### Step 1: Connect to EC2 Instance

**Windows (using Git Bash or WSL):**
```bash
# Navigate to where you saved the key
cd ~/Downloads

# Set correct permissions
chmod 400 metro-booking-key.pem

# Connect (replace with your instance IP)
ssh -i metro-booking-key.pem ubuntu@YOUR-EC2-PUBLIC-IP
```

### Step 2: Install System Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python, pip, and required tools
sudo apt install -y python3-pip python3-venv git nginx certbot python3-certbot-nginx ffmpeg

# Verify installations
python3 --version  # Should be 3.10+
pip3 --version
```

### Step 3: Upload Project Files

**Option A: Using Git (if you have a repository)**
```bash
cd /home/ubuntu
git clone https://github.com/your-username/metro-booking.git
cd metro-booking
```

**Option B: Using SCP from your local machine**

Open a new terminal on your local machine:

```bash
# Navigate to your project directory
cd path/to/metro-booking

# Upload entire project (replace with your EC2 IP and key path)
scp -i ~/Downloads/metro-booking-key.pem -r . ubuntu@YOUR-EC2-PUBLIC-IP:/home/ubuntu/metro-booking/
```

### Step 4: Setup Python Environment

Back on the EC2 instance:

```bash
cd /home/ubuntu/metro-booking

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Verify installations
pip list
```

### Step 5: Configure Environment Variables

```bash
# Create .env file
nano .env
```

Add your configuration with actual API keys and credentials. Required variables:
- SARVAM_API_KEY
- TWILIO_ACCOUNT_SID
- TWILIO_AUTH_TOKEN
- TWILIO_WHATSAPP_NUMBER
- AWS_ACCESS_KEY_ID (optional)
- AWS_SECRET_ACCESS_KEY (optional)
- AWS_REGION
- S3_BUCKET_NAME
- DYNAMODB_TABLE_NAME

**Important Notes:**
- AWS credentials are optional - system will use local storage if not provided
- Never commit the .env file to version control

**Save and exit:** Press `Ctrl+X`, then `Y`, then `Enter`

**Secure the .env file:**
```bash
chmod 600 .env
```

### Step 6: Test the Application

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Test run
python webhook.py
```

You should see:
```
🚇 Metro Booking WhatsApp Webhook Server
Twilio configured: True
Starting Flask server on port 5000...
```

**Test the health endpoint** (open new terminal):
```bash
curl http://localhost:5000/health
```

Should return:
```json
{
  "status": "healthy",
  "service": "Metro Booking Webhook",
  "twilio_configured": true
}
```

Press `Ctrl+C` to stop the test server.

---

## Part 3: Production Setup with Systemd

### Step 1: Create Systemd Service

```bash
sudo nano /etc/systemd/system/metro-webhook.service
```

Paste this configuration:

```ini
[Unit]
Description=Metro Booking WhatsApp Webhook Service
After=network.target

[Service]
Type=notify
User=ubuntu
Group=ubuntu
WorkingDirectory=/home/ubuntu/metro-booking
Environment="PATH=/home/ubuntu/metro-booking/venv/bin"
ExecStart=/home/ubuntu/metro-booking/venv/bin/gunicorn --workers 4 --bind 0.0.0.0:5000 --timeout 120 webhook:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Save and exit:** `Ctrl+X`, `Y`, `Enter`

### Step 2: Enable and Start Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service to start on boot
sudo systemctl enable metro-webhook

# Start the service
sudo systemctl start metro-webhook

# Check status
sudo systemctl status metro-webhook
```

Should show: `Active: active (running)`

**Useful commands:**
```bash
# View logs
sudo journalctl -u metro-webhook -f

# Restart service
sudo systemctl restart metro-webhook

# Stop service
sudo systemctl stop metro-webhook
```

---

## Part 4: Configure Nginx Reverse Proxy

### Step 1: Create Nginx Configuration

```bash
sudo nano /etc/nginx/sites-available/metro-booking
```

Paste this configuration:

```nginx
server {
    listen 80;
    server_name YOUR-EC2-PUBLIC-IP;  # Replace with your IP or domain

    client_max_body_size 20M;  # Allow large audio files

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
        proxy_connect_timeout 120s;
    }
}
```

**Save and exit**

### Step 2: Enable Site and Restart Nginx

```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/metro-booking /etc/nginx/sites-enabled/

# Remove default site
sudo rm /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx

# Enable Nginx to start on boot
sudo systemctl enable nginx
```

### Step 3: Test External Access

From your local machine:
```bash
curl http://YOUR-EC2-PUBLIC-IP/health
```

Should return the health check JSON.

---

## Part 5: Setup HTTPS with Let's Encrypt (Recommended)

### Option A: Using Domain Name (Recommended)

**Prerequisites:**
- You own a domain (e.g., `example.com`)
- Point an A record to your EC2 public IP

**Steps:**

1. **Update Nginx configuration:**
```bash
sudo nano /etc/nginx/sites-available/metro-booking
```

Change `server_name` to your domain:
```nginx
server_name metro.yourdomain.com;
```

2. **Get SSL certificate:**
```bash
sudo certbot --nginx -d metro.yourdomain.com
```

Follow the prompts:
- Enter email address
- Agree to terms
- Choose to redirect HTTP to HTTPS (option 2)

3. **Test auto-renewal:**
```bash
sudo certbot renew --dry-run
```

Your webhook URL is now: `https://metro.yourdomain.com/webhook`

### Option B: Using Self-Signed Certificate (Testing Only)

```bash
# Generate certificate
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/ssl/private/nginx-selfsigned.key \
  -out /etc/ssl/certs/nginx-selfsigned.crt

# Update Nginx config
sudo nano /etc/nginx/sites-available/metro-booking
```

Add SSL configuration:
```nginx
server {
    listen 443 ssl;
    server_name YOUR-EC2-PUBLIC-IP;

    ssl_certificate /etc/ssl/certs/nginx-selfsigned.crt;
    ssl_certificate_key /etc/ssl/private/nginx-selfsigned.key;

    # ... rest of configuration
}
```

**Note:** Twilio requires valid SSL certificates, so use Option A for production.

---

## Part 6: Configure Twilio WhatsApp

### Step 1: Get Your Webhook URL

- With domain: `https://metro.yourdomain.com/webhook`
- Without domain (HTTP only - not recommended): `http://YOUR-EC2-PUBLIC-IP/webhook`

### Step 2: Configure Twilio Sandbox

1. Go to: https://console.twilio.com/
2. Navigate to: **Messaging** → **Try it out** → **Send a WhatsApp message**
3. Click **Sandbox settings**
4. In "When a message comes in" field, enter your webhook URL:
   ```
   https://metro.yourdomain.com/webhook
   ```
5. HTTP Method: **POST**
6. Click **Save**

### Step 3: Join Sandbox

1. From the sandbox page, note your sandbox number (e.g., `+1 415 523 8886`)
2. Note the join code (e.g., `join abc-def`)
3. Send this message to the sandbox number on WhatsApp:
   ```
   join abc-def
   ```
4. You should receive a confirmation message

### Step 4: Test the Integration

Send a voice note to the Twilio WhatsApp number saying:
```
"vadapalani la irunthu alandur ku rendu ticket kudu"
```

You should receive:
1. Acknowledgment: "🎙️ Processing your voice booking request..."
2. Booking confirmation with QR code

---

## Part 7: Monitoring and Maintenance

### View Application Logs

```bash
# Real-time logs
sudo journalctl -u metro-webhook -f

# Last 100 lines
sudo journalctl -u metro-webhook -n 100

# Logs from today
sudo journalctl -u metro-webhook --since today
```

### View Nginx Logs

```bash
# Access logs
sudo tail -f /var/log/nginx/access.log

# Error logs
sudo tail -f /var/log/nginx/error.log
```

### Check Twilio Webhook Logs

1. Go to: https://console.twilio.com/
2. **Monitor** → **Logs** → **Messaging**
3. View all webhook requests and responses

### Monitor System Resources

```bash
# CPU and memory usage
htop

# Disk usage
df -h

# Service status
sudo systemctl status metro-webhook
```

### Restart Services

```bash
# Restart application
sudo systemctl restart metro-webhook

# Restart Nginx
sudo systemctl restart nginx

# Restart both
sudo systemctl restart metro-webhook nginx
```

---

## Part 8: Troubleshooting

### Issue: Service won't start

```bash
# Check logs for errors
sudo journalctl -u metro-webhook -n 50

# Common fixes:
# 1. Check .env file exists and has correct values
cat /home/ubuntu/metro-booking/.env

# 2. Check file permissions
ls -la /home/ubuntu/metro-booking/

# 3. Test manually
cd /home/ubuntu/metro-booking
source venv/bin/activate
python webhook.py
```

### Issue: Webhook not receiving messages

```bash
# 1. Check if service is running
sudo systemctl status metro-webhook

# 2. Check if port 80/443 is accessible
sudo netstat -tlnp | grep nginx

# 3. Check security group allows HTTP/HTTPS
# Go to EC2 Console → Security Groups → Check inbound rules

# 4. Test webhook locally
curl http://localhost:5000/health

# 5. Test webhook externally
curl http://YOUR-EC2-PUBLIC-IP/health
```

### Issue: Audio conversion fails

```bash
# Install pydub
source /home/ubuntu/metro-booking/venv/bin/activate
pip install pydub

# Verify ffmpeg is installed
ffmpeg -version

# If not installed
sudo apt install ffmpeg -y
```

### Issue: S3 upload fails

```bash
# Check AWS credentials
aws configure list

# Test S3 access (note: bucket is in us-east-1)
aws s3 ls s3://metro-booking-qr-codes/ --region us-east-1

# Check IAM permissions in AWS Console
```

### Issue: DynamoDB connection fails

```bash
# Test DynamoDB access (note: table is in us-east-1)
aws dynamodb describe-table --table-name metro_bookings --region us-east-1

# Check IAM permissions in AWS Console
```

### Issue: High latency or slow responses

This is expected due to cross-region setup (EC2 in ap-south-2, S3/DynamoDB in us-east-1):
- Typical latency: 150-250ms for cross-region calls
- This is acceptable for WhatsApp use case
- If latency is critical, consider moving S3/DynamoDB to ap-south-1 (Mumbai) or ap-south-2 (Hyderabad)

---

## Part 9: Security Best Practices

### 1. Restrict SSH Access

```bash
# Edit security group in EC2 Console
# Change SSH source from 0.0.0.0/0 to "My IP"
```

### 2. Setup Firewall

```bash
# Install UFW
sudo apt install ufw

# Allow SSH, HTTP, HTTPS
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status
```

### 3. Add Twilio Request Validation

Edit `webhook.py` to add signature validation (prevents unauthorized requests).

### 4. Regular Updates

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Update Python packages
cd /home/ubuntu/metro-booking
source venv/bin/activate
pip install --upgrade -r requirements.txt

# Restart service
sudo systemctl restart metro-webhook
```

### 5. Setup Automated Backups

```bash
# Create backup script
nano ~/backup.sh
```

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/ubuntu/backups"
mkdir -p $BACKUP_DIR

# Backup DynamoDB
aws dynamodb create-backup \
  --table-name metro_bookings \
  --backup-name metro-bookings-$DATE

# Backup .env and code
tar -czf $BACKUP_DIR/metro-booking-$DATE.tar.gz \
  /home/ubuntu/metro-booking

# Keep only last 7 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

```bash
# Make executable
chmod +x ~/backup.sh

# Add to crontab (daily at 2 AM)
crontab -e
```

Add this line:
```
0 2 * * * /home/ubuntu/backup.sh >> /home/ubuntu/backup.log 2>&1
```

---

## Part 10: Cost Optimization

### Estimated Monthly Costs

| Service | Configuration | Region | Cost |
|---------|--------------|--------|------|
| EC2 t4g.small | 24/7 | ap-south-2 | ~$10.58 |
| S3 Storage | 1 GB | us-east-1 | ~$0.02 |
| DynamoDB | On-demand, 1000 bookings | us-east-1 | ~$0.25 |
| Data Transfer | Cross-region (EC2→S3/DynamoDB) | | ~$1.00 |
| Data Transfer | 10 GB out to internet | | ~$0.90 |
| **Total** | | | **~$12.75/month** |

### Cost Saving Tips

1. **Stop instance** when not in use (development/testing)
2. **Setup S3 lifecycle policy** to delete old QR codes after 7 days
3. **Use DynamoDB on-demand pricing** (pay per request, no minimum)
4. **Setup CloudWatch alarms** for unexpected usage
5. **Monitor cross-region data transfer** (EC2 in ap-south-2 to S3/DynamoDB in us-east-1)

**Note:** Cross-region data transfer adds minimal cost (~$0.02/GB) but provides flexibility in resource placement.

---

## Quick Reference Commands

```bash
# Connect to EC2
ssh -i metro-booking-key.pem ubuntu@YOUR-EC2-IP

# View logs
sudo journalctl -u metro-webhook -f

# Restart service
sudo systemctl restart metro-webhook

# Check status
sudo systemctl status metro-webhook

# Test webhook
curl http://localhost:5000/health

# Update code
cd /home/ubuntu/metro-booking
git pull
sudo systemctl restart metro-webhook
```

---

## Next Steps

1. ✅ Test with multiple voice notes
2. ✅ Add more stations to `stations.py`
3. ✅ Customize fare matrix
4. ✅ Setup monitoring with CloudWatch
5. ✅ Add analytics dashboard
6. ✅ Move from Twilio Sandbox to Production WhatsApp number

---

## Support Resources

- **AWS Documentation:** https://docs.aws.amazon.com/
- **Twilio WhatsApp Docs:** https://www.twilio.com/docs/whatsapp
- **Sarvam AI Docs:** https://docs.sarvam.ai/
- **Flask Deployment:** https://flask.palletsprojects.com/en/latest/deploying/

---

**Your Metro Booking System is now live on AWS! 🎉**
