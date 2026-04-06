"""Booking logic with DynamoDB and local fallback"""
import json
import random
import string
from datetime import datetime
from pathlib import Path
from config import (
    AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION,
    DYNAMODB_TABLE_NAME, BOOKINGS_FILE
)
from stations import get_default_fare

# Try to import boto3, but don't fail if not available
try:
    import boto3
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False


def generate_token():
    """Generate unique booking token"""
    random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"TKN{random_chars}"


def get_fare(from_station, to_station):
    """Get fare for station pair"""
    # Try DynamoDB first if configured
    if BOTO3_AVAILABLE and AWS_ACCESS_KEY_ID and DYNAMODB_TABLE_NAME:
        try:
            dynamodb = boto3.resource(
                'dynamodb',
                region_name=AWS_REGION,
                aws_access_key_id=AWS_ACCESS_KEY_ID,
                aws_secret_access_key=AWS_SECRET_ACCESS_KEY
            )
            table = dynamodb.Table(DYNAMODB_TABLE_NAME)
            
            # Query for fare (assuming table has station pairs)
            response = table.get_item(
                Key={
                    'from_station': from_station,
                    'to_station': to_station
                }
            )
            
            if 'Item' in response:
                return response['Item'].get('fare', get_default_fare(from_station, to_station))
        except Exception as e:
            print(f"DynamoDB query failed: {e}, using fallback")
    
    # Fallback to local fare matrix
    return get_default_fare(from_station, to_station)


def save_booking_dynamodb(booking_data):
    """Save booking to DynamoDB"""
    try:
        dynamodb = boto3.resource(
            'dynamodb',
            region_name=AWS_REGION,
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY
        )
        table = dynamodb.Table(DYNAMODB_TABLE_NAME)
        table.put_item(Item=booking_data)
        return True
    except Exception as e:
        print(f"DynamoDB save failed: {e}")
        return False


def save_booking_local(booking_data):
    """Save booking to local JSON file"""
    try:
        bookings = []
        if BOOKINGS_FILE.exists():
            with open(BOOKINGS_FILE, 'r') as f:
                bookings = json.load(f)
        
        bookings.append(booking_data)
        
        with open(BOOKINGS_FILE, 'w') as f:
            json.dump(bookings, f, indent=2)
        
        return True
    except Exception as e:
        print(f"Local save failed: {e}")
        return False


def create_booking(from_station, to_station, ticket_count):
    """
    Create a new booking
    
    Returns: (booking_data, error)
    """
    # Generate token
    token = generate_token()
    
    # Get fare
    fare_per_ticket = get_fare(from_station, to_station)
    total_fare = fare_per_ticket * ticket_count
    
    # Create booking record
    booking_data = {
        "token": token,
        "from_station": from_station,
        "to_station": to_station,
        "ticket_count": ticket_count,
        "fare_per_ticket": fare_per_ticket,
        "total_fare": total_fare,
        "timestamp": datetime.now().isoformat()
    }
    
    # Try to save to DynamoDB first
    saved = False
    if BOTO3_AVAILABLE and AWS_ACCESS_KEY_ID and DYNAMODB_TABLE_NAME:
        saved = save_booking_dynamodb(booking_data)
    
    # Fallback to local storage
    if not saved:
        saved = save_booking_local(booking_data)
    
    if not saved:
        return None, "Failed to save booking"
    
    return booking_data, None


if __name__ == "__main__":
    # Test booking creation
    booking, error = create_booking("Vadapalani", "Alandur", 2)
    if error:
        print(f"Error: {error}")
    else:
        print(f"Booking created: {json.dumps(booking, indent=2)}")
