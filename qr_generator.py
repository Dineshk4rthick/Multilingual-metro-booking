"""QR Code generation and S3 upload"""
import qrcode
import json
import logging
from pathlib import Path
from config import (
    AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION,
    S3_BUCKET_NAME, QR_DIR
)

logger = logging.getLogger(__name__)

# Try to import boto3
try:
    import boto3
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False
    logger.warning("boto3 not available, QR codes will be saved locally only")


def generate_qr_code(booking_data):
    """
    Generate QR code from booking data
    
    Returns: (qr_path or url, error)
    """
    logger.info(f"Generating QR code for booking: {booking_data['token']}")
    
    # Create QR payload
    qr_payload = json.dumps({
        "token": booking_data["token"],
        "from": booking_data["from_station"],
        "to": booking_data["to_station"],
        "tickets": booking_data["ticket_count"],
        "total_fare": booking_data["total_fare"],
        "timestamp": booking_data["timestamp"]
    })
    
    # Generate QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_payload)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save locally first
    qr_filename = f"{booking_data['token']}.png"
    local_path = QR_DIR / qr_filename
    img.save(local_path)
    logger.info(f"QR code saved locally: {local_path}")
    
    # Try to upload to S3
    if BOTO3_AVAILABLE and AWS_ACCESS_KEY_ID and S3_BUCKET_NAME:
        try:
            logger.info(f"Uploading QR code to S3 bucket: {S3_BUCKET_NAME}")
            s3_client = boto3.client(
                's3',
                region_name=AWS_REGION,
                aws_access_key_id=AWS_ACCESS_KEY_ID,
                aws_secret_access_key=AWS_SECRET_ACCESS_KEY
            )
            
            # Upload file
            s3_client.upload_file(
                str(local_path),
                S3_BUCKET_NAME,
                qr_filename,
                ExtraArgs={'ContentType': 'image/png'}
            )
            
            # Generate pre-signed URL (valid for 10 minutes)
            url = s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': S3_BUCKET_NAME, 'Key': qr_filename},
                ExpiresIn=600  # 10 minutes
            )
            
            logger.info(f"QR code uploaded to S3, URL generated")
            return url, None
        
        except Exception as e:
            logger.error(f"S3 upload failed: {e}, using local file")
    
    # Return local path as fallback
    logger.info("Using local QR code path")
    return str(local_path), None


if __name__ == "__main__":
    # Test QR generation
    test_booking = {
        "token": "TKNTEST1",
        "from_station": "Vadapalani",
        "to_station": "Alandur",
        "ticket_count": 2,
        "fare_per_ticket": 16,
        "total_fare": 32,
        "timestamp": "2026-04-03T10:30:00"
    }
    
    qr_path, error = generate_qr_code(test_booking)
    if error:
        print(f"Error: {error}")
    else:
        print(f"QR code generated: {qr_path}")
