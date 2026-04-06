"""Flask webhook for Twilio WhatsApp integration
Supports multilingual voice input: Tamil, Telugu, Hindi, English
"""
from flask import Flask, request, Response
from twilio.twiml.messaging_response import MessagingResponse
import requests
from pathlib import Path
import os
import logging
import sys

from config import (
    TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN,
    TEMP_DIR
)
from stt import transcribe_audio
from nlu import parse_booking_request
from booking import create_booking
from qr_generator import generate_qr_code


app = Flask(__name__)

# Configure logging to stdout (so gunicorn can capture it)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)


def download_audio_from_twilio(media_url, auth):
    """Download audio file from Twilio media URL"""
    try:
        response = requests.get(media_url, auth=auth, timeout=30)
        if response.status_code == 200:
            # Save to temporary file
            temp_file = TEMP_DIR / f"audio_{os.urandom(8).hex()}.ogg"
            with open(temp_file, 'wb') as f:
                f.write(response.content)
            return temp_file, None
        else:
            return None, f"Failed to download audio: {response.status_code}"
    except Exception as e:
        return None, f"Error downloading audio: {str(e)}"


def convert_audio_to_wav(input_file):
    """Convert audio file to WAV format (16kHz mono)"""
    try:
        # Try using pydub if available
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_file(input_file)
            audio = audio.set_frame_rate(16000).set_channels(1)
            
            output_file = input_file.with_suffix('.wav')
            audio.export(output_file, format='wav')
            return output_file, None
        except ImportError:
            # If pydub not available, try ffmpeg directly
            import subprocess
            output_file = input_file.with_suffix('.wav')
            result = subprocess.run([
                'ffmpeg', '-i', str(input_file),
                '-ar', '16000', '-ac', '1',
                str(output_file)
            ], capture_output=True)
            
            if result.returncode == 0:
                return output_file, None
            else:
                return None, "Audio conversion failed. Please install pydub or ffmpeg."
    except Exception as e:
        return None, f"Error converting audio: {str(e)}"


def format_booking_message(booking_data, qr_url=None):
    """Format booking confirmation message"""
    message = f"""✅ *Booking Confirmed!*

📍 *From:* {booking_data['from_station']}
📍 *To:* {booking_data['to_station']}
🎫 *Tickets:* {booking_data['ticket_count']}
💰 *Fare:* ₹{booking_data['total_fare']} (₹{booking_data['fare_per_ticket']} each)
🔖 *Token:* {booking_data['token']}"""
    
    if qr_url:
        message += f"\n\n🎫 *Your QR Ticket:* {qr_url}\n\nShow this QR code at the metro station."
    else:
        message += "\n\nYour QR code ticket is attached below. Show this at the metro station."
    
    return message


@app.route('/webhook', methods=['POST'])
def webhook():
    """Handle incoming WhatsApp messages from Twilio"""
    try:
        # Get message details
        from_number = request.form.get('From')
        num_media = int(request.form.get('NumMedia', 0))
        
        logger.info(f"Received message from {from_number}, NumMedia: {num_media}")
        
        # Create TwiML response object
        resp = MessagingResponse()
        
        # Check if voice note is attached
        if num_media == 0:
            resp.message("Please send a voice note with your booking request.\n\nExample: Say 'vadapalani la irunthu alandur ku rendu ticket kudu'")
            return Response(str(resp), mimetype='application/xml')
        
        # Get media URL
        media_url = request.form.get('MediaUrl0')
        media_content_type = request.form.get('MediaContentType0', '')
        
        # Check if it's audio
        if not media_content_type.startswith('audio/'):
            resp.message("Please send a voice note (audio message) with your booking request.")
            return Response(str(resp), mimetype='application/xml')
        
        # Process booking synchronously
        auth = (TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # Download audio file
        logger.info(f"Downloading audio from: {media_url}")
        audio_file, error = download_audio_from_twilio(media_url, auth)
        
        if error:
            logger.error(f"Audio download failed: {error}")
            resp.message(f"❌ Error: {error}")
            return Response(str(resp), mimetype='application/xml')
        
        logger.info(f"Audio downloaded: {audio_file}")
        
        # Convert to WAV format
        logger.info("Converting audio to WAV...")
        wav_file, error = convert_audio_to_wav(audio_file)
        
        if error:
            logger.warning(f"Audio conversion failed: {error}, using original file")
            wav_file = audio_file
        else:
            logger.info(f"Audio converted: {wav_file}")
        
        # Transcribe audio
        logger.info("Transcribing audio...")
        transcript, error = transcribe_audio(wav_file)
        
        # Clean up temp files
        try:
            audio_file.unlink()
            if wav_file != audio_file and wav_file.exists():
                wav_file.unlink()
        except:
            pass
        
        if error:
            logger.error(f"Transcription failed: {error}")
            resp.message(f"❌ Transcription Error: {error}")
            return Response(str(resp), mimetype='application/xml')
        
        logger.info(f"Transcript: {transcript}")
        
        # Parse booking request
        logger.info("Parsing booking request...")
        booking_details, parse_error = parse_booking_request(transcript)
        
        if parse_error:
            logger.error(f"Parsing failed: {parse_error}")
            resp.message(f"❌ {parse_error}\n\n📝 You said: {transcript}")
            return Response(str(resp), mimetype='application/xml')
        
        logger.info(f"Booking details: {booking_details}")
        
        # Create booking
        logger.info("Creating booking...")
        booking_data, booking_error = create_booking(
            booking_details["from_station"],
            booking_details["to_station"],
            booking_details["ticket_count"]
        )
        
        if booking_error:
            logger.error(f"Booking creation failed: {booking_error}")
            resp.message(f"❌ Booking Error: {booking_error}")
            return Response(str(resp), mimetype='application/xml')
        
        logger.info(f"Booking created: {booking_data['token']}")
        
        # Generate QR code
        logger.info("Generating QR code...")
        qr_path, qr_error = generate_qr_code(booking_data)
        
        if qr_error:
            logger.warning(f"QR generation warning: {qr_error}")
        
        # Create QR code using public API (like old project) for direct image display
        qr_data = f"CMRL TICKET\nID: {booking_data['token']}\nFROM: {booking_data['from_station']}\nTO: {booking_data['to_station']}\nFARE: ₹{booking_data['total_fare']}\nTICKETS: {booking_data['ticket_count']}"
        qr_api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={requests.utils.quote(qr_data)}"
        
        logger.info(f"QR API URL: {qr_api_url}")
        
        # Format confirmation message without QR URL (will attach as media)
        confirmation_msg = format_booking_message(booking_data, None)
        
        # Send confirmation via TwiML with QR as media
        logger.info("Sending confirmation via TwiML response...")
        msg = resp.message(confirmation_msg)
        msg.media(qr_api_url)
        
        logger.info(f"QR code attached via API: {qr_api_url}")
        logger.info("Booking process completed successfully")
        
        # Log the TwiML for debugging
        twiml_str = str(resp)
        logger.info(f"TwiML Response length: {len(twiml_str)} bytes")
        logger.info(f"TwiML Response: {twiml_str[:500]}...")  # Log first 500 chars
        
        return Response(twiml_str, mimetype='application/xml')
    
    except Exception as e:
        logger.exception(f"Webhook error: {str(e)}")
        resp = MessagingResponse()
        resp.message(f"❌ System Error: {str(e)}")
        return Response(str(resp), mimetype='application/xml')


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Metro Booking Webhook",
        "twilio_configured": bool(TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN)
    }


@app.route('/test-twiml', methods=['POST'])
def test_twiml():
    """Test endpoint to verify TwiML responses work"""
    logger.info("Test TwiML endpoint called")
    resp = MessagingResponse()
    resp.message("✅ TwiML test successful! Your webhook is working.")
    twiml_str = str(resp)
    logger.info(f"Test TwiML: {twiml_str}")
    return Response(twiml_str, mimetype='application/xml')


if __name__ == '__main__':
    print("🚇 Metro Booking WhatsApp Webhook Server")
    print(f"Twilio configured: {bool(TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN)}")
    print("Starting Flask server on port 5000...")
    app.run(host='0.0.0.0', port=5000, debug=True)
