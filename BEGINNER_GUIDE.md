# 🎓 Complete Beginner's Guide - EC2 Setup from Scratch

This guide assumes you've never worked with EC2 before. Follow every step carefully.

---

## Part 1: Prepare Your Local Machine (Windows)

### Step 1: Create .env File Locally

The `.env` file contains your secret keys and configuration. You'll create it on your local machine first, then upload it to EC2.

1. **Open your project folder:**
   - Navigate to: `metro-booking` folder on your computer
   - You should see files like `webhook.py`, `config.py`, etc.

2. **Create a new file named `.env`** (exactly this name, with the dot at the start)
   
   **On Windows:**
   - Right-click in the folder → New → Text Document
   - Name it `.env` (remove the .txt extension)
   - If Windows won't let you remove extension, open Command Prompt in this folder and type:
     ```cmd
     type nul > .env
     ```

3. **Open `.env` file with Notepad** and add your configuration with actual API keys and credentials.

Required variables:
- SARVAM_API_KEY
- TWILIO_ACCOUNT_SID
- TWILIO_AUTH_TOKEN
- TWILIO_WHATSAPP_NUMBER
- AWS_ACCESS_KEY_ID (optional)
- AWS_SECRET_ACCESS_KEY (optional)
- AWS_REGION
- S3_BUCKET_NAME
- DYNAMODB_TABLE_NAME

4. **Save the file** (Ctrl+S)

5. **IMPORTANT:** Never share this file or upload it to GitHub!

### Step 2: Install Required Tools on Windows

You need these tools to connect to EC2:

**Option A: Use Git Bash (Recommended)**

1. Download Git for Windows: https://git-scm.com/download/win
2. Install with default settings
3. Git Bash will be installed automatically
4. You'll use Git Bash for SSH and SCP commands

**Option B: Use Windows PowerShell (Built-in)**

PowerShell is already installed on Windows, but SSH commands work better in Git Bash.

---

## Part 2: Launch EC2 Instance (AWS Console)

### Step 1: Login to AWS

1. Go to: https://aws.amazon.com/console/
2. Click **Sign In to the Console**
3. Enter your credentials

### Step 2: Switch to Hyderabad Region

1. Look at the top-right corner of AWS Console
2. Click on the region dropdown (might say "N. Virginia" or something else)
3. Select: **Asia Pacific (Hyderabad) ap-south-2**
4. Wait for the page to reload

### Step 3: Go to EC2 Service

1. In the search bar at top, type: `EC2`
2. Click on **EC2** (Virtual Servers in the Cloud)
3. You'll see the EC2 Dashboard

### Step 4: Launch Instance

1. Click the orange **Launch instances** button
2. You'll see a form with many options

### Step 5: Configure Instance Settings

**Name and tags:**
- Name: `metro-booking-server`

**Application and OS Images (AMI):**
- Click on **Quick Start** tab
- Select: **Ubuntu**
- Choose: **Ubuntu Pro 22.04 LTS** or **Ubuntu Server 22.04 LTS**
- Architecture: **64-bit (Arm)** (important for t4g instances)

**Instance type:**
- Click on the dropdown
- Search for: `t4g.small`
- Select: **t4g.small** (2 vCPU, 2 GB Memory)

**Key pair (login):**
- Click: **Create new key pair**
- Key pair name: `metro-booking-key`
- Key pair type: **RSA**
- Private key file format: **.pem**
- Click **Create key pair**
- **IMPORTANT:** A file named `metro-booking-key.pem` will download
- **Save this file safely!** You can't download it again
- Move it to a safe location like: `C:\Users\YourName\aws-keys\`

**Network settings:**
- Click **Edit** button
- Auto-assign public IP: **Enable**
- Firewall (security groups): **Create security group**
- Security group name: `metro-booking-sg`
- Description: `Security group for metro booking server`

**Add these security group rules:**

| Type | Protocol | Port Range | Source | Description |
|------|----------|------------|--------|-------------|
| SSH | TCP | 22 | My IP | SSH access |
| HTTP | TCP | 80 | Anywhere (0.0.0.0/0) | HTTP access |
| HTTPS | TCP | 443 | Anywhere (0.0.0.0/0) | HTTPS access |
| Custom TCP | TCP | 5000 | Anywhere (0.0.0.0/0) | Flask app (temporary) |

To add each rule:
- Click **Add security group rule**
- Select Type from dropdown
- Source will auto-fill for most types
- For SSH, select "My IP" to restrict access to your IP only

**Configure storage:**
- Leave default: **8 GB gp3**

**Advanced details:**
- Leave everything as default

### Step 6: Launch

1. Review your settings on the right side panel
2. Click **Launch instance** (orange button at bottom)
3. You'll see: "Successfully initiated launch of instance"
4. Click **View all instances**

### Step 7: Wait for Instance to Start

1. You'll see your instance in the list
2. **Instance State** will show "Pending" → wait 1-2 minutes
3. When it shows **Running** with a green dot, it's ready
4. **Instance State Checks** will show "Initializing" → wait another 2-3 minutes
5. When it shows **2/2 checks passed**, you can connect

### Step 8: Get Instance Details

1. Click on your instance (the checkbox or the instance ID)
2. Look at the **Details** tab below
3. Find and note down:
   - **Public IPv4 address** (example: 13.232.45.67)
   - **Public IPv4 DNS** (example: ec2-13-232-45-67.ap-south-2.compute.amazonaws.com)

**Write these down! You'll need them.**

---

## Part 3: Connect to EC2 Instance

### Step 1: Prepare Your Key File

1. Open **Git Bash** (right-click on desktop → Git Bash Here)

2. Navigate to where you saved the key file:
   ```bash
   cd /c/Users/YourName/aws-keys/
   ```
   (Replace `YourName` with your actual Windows username)

3. Set correct permissions on the key file:
   ```bash
   chmod 400 metro-booking-key.pem
   ```

4. Verify the file:
   ```bash
   ls -la metro-booking-key.pem
   ```
   Should show: `-r--------`

### Step 2: Connect via SSH

1. In Git Bash, type this command (replace `YOUR-EC2-PUBLIC-IP` with your actual IP):
   ```bash
   ssh -i metro-booking-key.pem ubuntu@YOUR-EC2-PUBLIC-IP
   ```

   Example:
   ```bash
   ssh -i metro-booking-key.pem ubuntu@13.232.45.67
   ```

2. First time connecting, you'll see:
   ```
   The authenticity of host '13.232.45.67' can't be established.
   Are you sure you want to continue connecting (yes/no)?
   ```
   Type: `yes` and press Enter

3. You should see:
   ```
   Welcome to Ubuntu 22.04 LTS
   ubuntu@ip-172-31-x-x:~$
   ```

**Congratulations! You're now connected to your EC2 instance!**

---

## Part 4: Setup Server (On EC2)

You're now typing commands on the EC2 server (not your local machine).

### Step 1: Update System

```bash
sudo apt update && sudo apt upgrade -y
```

This will take 2-3 minutes. Wait for it to complete.

### Step 2: Install Required Software

```bash
sudo apt install -y python3-pip python3-venv nginx certbot python3-certbot-nginx ffmpeg
```

This will take 3-5 minutes.

### Step 3: Verify Installations

```bash
python3 --version
```
Should show: `Python 3.10.x` or higher

```bash
pip3 --version
```
Should show pip version

```bash
nginx -v
```
Should show nginx version

### Step 4: Create Project Directory

```bash
mkdir -p /home/ubuntu/metro-booking
cd /home/ubuntu/metro-booking
```

Now you're in the project directory on EC2.

---

## Part 5: Upload Project Files from Local to EC2

### Step 1: Open a NEW Terminal on Your Local Machine

**Important:** Don't close your SSH connection. Open a NEW Git Bash window.

1. Right-click on desktop → **Git Bash Here**
2. This is your LOCAL terminal (not EC2)

### Step 2: Navigate to Your Project Folder

```bash
cd /c/Users/YourName/path/to/metro-booking
```

Replace with your actual path. Example:
```bash
cd /c/Users/John/Desktop/metro-booking
```

### Step 3: Upload All Files Using SCP

```bash
scp -i /c/Users/YourName/aws-keys/metro-booking-key.pem -r * ubuntu@YOUR-EC2-PUBLIC-IP:/home/ubuntu/metro-booking/
```

**Replace:**
- `/c/Users/YourName/aws-keys/metro-booking-key.pem` with your key file path
- `YOUR-EC2-PUBLIC-IP` with your EC2 IP address

**Example:**
```bash
scp -i /c/Users/John/aws-keys/metro-booking-key.pem -r * ubuntu@13.232.45.67:/home/ubuntu/metro-booking/
```

This will upload all files. You'll see progress:
```
webhook.py                100%  5KB   500KB/s   00:01
config.py                 100%  1KB   100KB/s   00:01
...
```

Wait for all files to upload (1-2 minutes).

### Step 4: Verify Files Were Uploaded

Go back to your **EC2 SSH terminal** and type:

```bash
cd /home/ubuntu/metro-booking
ls -la
```

You should see all your files:
```
webhook.py
config.py
stt.py
nlu.py
booking.py
qr_generator.py
stations.py
requirements.txt
.env
...
```

**Important:** Make sure `.env` file is there!

---

## Part 6: Setup Python Environment (On EC2)

Back in your EC2 SSH terminal:

### Step 1: Create Virtual Environment

```bash
cd /home/ubuntu/metro-booking
python3 -m venv venv
```

### Step 2: Activate Virtual Environment

```bash
source venv/bin/activate
```

Your prompt will change to show `(venv)`:
```
(venv) ubuntu@ip-172-31-x-x:~/metro-booking$
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will take 3-5 minutes. You'll see packages being installed.

### Step 4: Verify .env File

```bash
cat .env
```

You should see your configuration. If it shows "No such file", you need to create it:

```bash
nano .env
```

Paste your configuration (from Part 1), then:
- Press `Ctrl+X`
- Press `Y`
- Press `Enter`

### Step 5: Secure .env File

```bash
chmod 600 .env
```

### Step 6: Test the Application

```bash
python webhook.py
```

You should see:
```
🚇 Metro Booking WhatsApp Webhook Server
Twilio configured: True
Starting Flask server on port 5000...
```

**If you see errors:**
- Check your .env file has correct values
- Make sure all dependencies installed correctly

Press `Ctrl+C` to stop the test server.

---

## Part 7: Setup Systemd Service (Auto-start)

### Step 1: Create Service File

```bash
sudo nano /etc/systemd/system/metro-webhook.service
```

### Step 2: Paste This Configuration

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

Save and exit:
- Press `Ctrl+X`
- Press `Y`
- Press `Enter`

### Step 3: Enable and Start Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable metro-webhook
sudo systemctl start metro-webhook
```

### Step 4: Check Service Status

```bash
sudo systemctl status metro-webhook
```

Should show:
```
● metro-webhook.service - Metro Booking WhatsApp Webhook Service
   Active: active (running)
```

Press `Q` to exit.

---

## Part 8: Setup Nginx (Web Server)

### Step 1: Create Nginx Configuration

```bash
sudo nano /etc/nginx/sites-available/metro-booking
```

### Step 2: Paste This Configuration

Replace `YOUR-EC2-PUBLIC-IP` with your actual IP:

```nginx
server {
    listen 80;
    server_name YOUR-EC2-PUBLIC-IP;

    client_max_body_size 20M;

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

Save and exit: `Ctrl+X`, `Y`, `Enter`

### Step 3: Enable Site

```bash
sudo ln -s /etc/nginx/sites-available/metro-booking /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
```

### Step 4: Test and Restart Nginx

```bash
sudo nginx -t
```

Should show: `syntax is ok` and `test is successful`

```bash
sudo systemctl restart nginx
sudo systemctl enable nginx
```

### Step 5: Test External Access

On your **local machine** (Git Bash), test:

```bash
curl http://YOUR-EC2-PUBLIC-IP/health
```

Should return:
```json
{
  "status": "healthy",
  "service": "Metro Booking Webhook",
  "twilio_configured": true
}
```

**If this works, your server is running correctly!**

---

## Part 9: Configure Twilio

### Step 1: Get Your Webhook URL

Your webhook URL is:
```
http://YOUR-EC2-PUBLIC-IP/webhook
```

Example: `http://13.232.45.67/webhook`

### Step 2: Configure Twilio Sandbox

1. Go to: https://console.twilio.com/
2. Login with your Twilio account
3. Navigate to: **Messaging** → **Try it out** → **Send a WhatsApp message**
4. You'll see the WhatsApp Sandbox page
5. Click **Sandbox settings** (top right)

### Step 3: Set Webhook URL

1. Find: "When a message comes in"
2. Paste your webhook URL: `http://YOUR-EC2-PUBLIC-IP/webhook`
3. HTTP Method: **POST**
4. Click **Save**

### Step 4: Join Sandbox

1. Go back to the Sandbox page
2. You'll see instructions like:
   ```
   Send "join abc-def" to +1 415 523 8886
   ```
3. Open WhatsApp on your phone
4. Send that exact message to that number
5. You'll receive a confirmation message

---

## Part 10: Test the Complete System

### Step 1: Send a Voice Note

1. Open WhatsApp
2. Go to the conversation with Twilio sandbox number
3. Record a voice note saying:
   ```
   "vadapalani la irunthu alandur ku rendu ticket kudu"
   ```
4. Send the voice note

### Step 2: Wait for Response

You should receive:
1. First message: "🎙️ Processing your voice booking request..."
2. Second message: Booking confirmation with QR code

**Example response:**
```
✅ Booking Confirmed!

📍 From: Vadapalani
📍 To: Alandur
🎫 Tickets: 2
💰 Fare: ₹32 (₹16 each)
🔖 Token: TKNXYZ123

Your QR code ticket is attached below.
```

### Step 3: If It Doesn't Work

**Check EC2 logs:**
```bash
sudo journalctl -u metro-webhook -f
```

**Check Twilio logs:**
1. Go to Twilio Console
2. Monitor → Logs → Messaging
3. Look for errors

---

## Part 11: Common Issues and Solutions

### Issue: Can't connect to EC2 via SSH

**Solution:**
```bash
# Check key file permissions
chmod 400 metro-booking-key.pem

# Try with verbose output to see error
ssh -v -i metro-booking-key.pem ubuntu@YOUR-EC2-IP
```

### Issue: SCP upload fails

**Solution:**
```bash
# Make sure directory exists on EC2 first
ssh -i metro-booking-key.pem ubuntu@YOUR-EC2-IP "mkdir -p /home/ubuntu/metro-booking"

# Then try upload again
scp -i metro-booking-key.pem -r * ubuntu@YOUR-EC2-IP:/home/ubuntu/metro-booking/
```

### Issue: Service won't start

**Solution:**
```bash
# Check logs
sudo journalctl -u metro-webhook -n 50

# Common fix: Check .env file
cat /home/ubuntu/metro-booking/.env

# Restart service
sudo systemctl restart metro-webhook
```

### Issue: Webhook returns 502 Bad Gateway

**Solution:**
```bash
# Check if service is running
sudo systemctl status metro-webhook

# Check if it's listening on port 5000
sudo netstat -tlnp | grep 5000

# Restart both services
sudo systemctl restart metro-webhook nginx
```

### Issue: "Twilio configured: False"

**Solution:**
Your .env file is missing Twilio credentials. Edit it:
```bash
nano /home/ubuntu/metro-booking/.env
```
Add correct values, save, then restart:
```bash
sudo systemctl restart metro-webhook
```

---

## Part 12: Useful Commands Reference

### SSH Connection
```bash
# Connect to EC2
ssh -i /path/to/metro-booking-key.pem ubuntu@YOUR-EC2-IP

# Disconnect from EC2
exit
```

### Upload Files
```bash
# Upload single file
scp -i /path/to/key.pem file.py ubuntu@YOUR-EC2-IP:/home/ubuntu/metro-booking/

# Upload entire directory
scp -i /path/to/key.pem -r metro-booking ubuntu@YOUR-EC2-IP:/home/ubuntu/
```

### Service Management
```bash
# Check status
sudo systemctl status metro-webhook

# Start service
sudo systemctl start metro-webhook

# Stop service
sudo systemctl stop metro-webhook

# Restart service
sudo systemctl restart metro-webhook

# View logs
sudo journalctl -u metro-webhook -f
```

### Test Webhook
```bash
# From local machine
curl http://YOUR-EC2-IP/health

# From EC2
curl http://localhost:5000/health
```

---

## Part 13: Next Steps

1. ✅ **Setup HTTPS** - Follow SETUP_GUIDE.md Part 5 for Let's Encrypt SSL
2. ✅ **Add monitoring** - Setup CloudWatch alarms
3. ✅ **Backup strategy** - Setup automated backups
4. ✅ **Add more stations** - Edit `stations.py`
5. ✅ **Customize fares** - Edit fare matrix in `stations.py`

---

## Quick Troubleshooting Checklist

Before asking for help, check:

- [ ] EC2 instance is running (AWS Console)
- [ ] Security group allows ports 22, 80, 443, 5000
- [ ] Service is running: `sudo systemctl status metro-webhook`
- [ ] .env file exists and has correct values
- [ ] Nginx is running: `sudo systemctl status nginx`
- [ ] Can access health endpoint: `curl http://YOUR-EC2-IP/health`
- [ ] Twilio webhook URL is correct
- [ ] Joined Twilio sandbox

---

**You're all set! Your Metro Booking System is now live on AWS! 🎉**

If you encounter any issues, check the logs first:
```bash
sudo journalctl -u metro-webhook -f
```
