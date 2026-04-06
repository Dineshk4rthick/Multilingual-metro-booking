# 🚇 Multilingual Metro Ticket Booking System

WhatsApp-based Chennai Metro ticket booking system supporting Tamil, Telugu, Hindi, English, and mixed languages (Tanglish, Tenglish, Hinglish).

## Features

- WhatsApp voice note input in Tamil/Telugu/Hindi/English and mixed languages
- Automatic speech transcription using Sarvam AI
- Fuzzy station name matching with alias support
- Route-based fare calculation (sequential station order)
- Fare structure: ≤3 stations=₹10, 4-6=₹20, 7-9=₹30, 10+=₹40
- QR code ticket generation via WhatsApp
- AWS integration with local fallbacks
- Station aliases (e.g., "Ashok Pillar" → "Ashok Nagar")

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Optional: Install ffmpeg or pydub for audio conversion:
```bash
pip install pydub
```

### 2. Configure Environment

Create a `.env` file in the project root with your API credentials.

See the setup guides (SETUP_GUIDE.md or BEGINNER_GUIDE.md) for detailed configuration instructions.

### 3. Run the Webhook Server

```bash
python webhook.py
```

The server will start on `http://0.0.0.0:5000`

### 4. Configure Twilio Webhook

1. Go to Twilio Console → WhatsApp Sandbox
2. Set the webhook URL to: `https://your-domain.com/webhook`
3. For local testing, use ngrok:
   ```bash
   ngrok http 5000
   ```
   Then use the ngrok URL: `https://xxxxx.ngrok.io/webhook`

## Usage

1. Send a WhatsApp message to your Twilio WhatsApp number
2. Record and send a voice note with your booking request
3. Examples:
   - Tamil: "vadapalani la irunthu alandur ku rendu ticket kudu"
   - Telugu: "ashok pillar nunchi cmbt ku oka ticket book cheyandi"
   - Hindi: "airport se vadapalani tak ek ticket dijiye"
   - Hinglish: "koyambedu se alandur tak do ticket chahiye"
   - English: "book 2 tickets from airport to guindy"
4. Receive booking confirmation and QR code via WhatsApp

## Supported Patterns

**Tamil:**
- `[STATION] la irunthu [STATION] ku [COUNT] ticket kudu`
- `[STATION] irundu [STATION] ku [COUNT] ticket kudunga`

**Telugu:**
- `[STATION] nunchi [STATION] ku [COUNT] ticket book cheyandi`
- `[STATION] lonchi [STATION] ki [COUNT] ticket ivvandi`

**Hindi:**
- `[STATION] se [STATION] tak [COUNT] ticket dijiye`
- `[STATION] se [STATION] ko [COUNT] ticket chahiye`

**English:**
- `[STATION] from [STATION] to [COUNT] ticket give`
- `book [COUNT] tickets from [STATION] to [STATION]`

**Mixed Languages:**
- `[COUNT] ticket [STATION] se [STATION] tak`
- `[STATION] la irunthu [STATION] to [COUNT] ticket`

## Project Structure

```
metro-booking/
├── webhook.py          # Flask webhook for WhatsApp
├── stt.py              # Speech-to-text with Sarvam AI
├── nlu.py              # NLU parser with fuzzy matching
├── booking.py          # Booking logic with DynamoDB
├── qr_generator.py     # QR code generation
├── stations.py         # Chennai Metro stations list
├── config.py           # Configuration
└── requirements.txt    # Dependencies
```

## Tech Stack

- Python 3.8+
- Flask (Webhook server)
- Twilio (WhatsApp integration)
- Sarvam AI (STT)
- RapidFuzz (fuzzy matching)
- boto3 (AWS)
- qrcode (QR generation)

## API Endpoints

- `POST /webhook` - Twilio WhatsApp webhook
- `GET /health` - Health check endpoint
