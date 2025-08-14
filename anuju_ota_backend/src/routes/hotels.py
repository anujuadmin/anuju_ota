from flask import Blueprint, request, jsonify
from src.services.amadeus_service import AmadeusService
from src.services.test_service import TestAmadeusService
from src.models.user import db
from src.models.booking import Booking, Hotel
from datetime import datetime
import uuid
import os

hotels_bp = Blueprint('hotels', __name__)

# Use test service if API credentials are not configured
if os.getenv('AMADEUS_CLIENT_ID') and os.getenv('AMADEUS_CLIENT_SECRET'):
    amadeus = AmadeusService()
else:
    amadeus = TestAmadeusService()

@hotels_bp.route('/search', methods=['POST'])
def search_hotels():
    """Search for hotels"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['city_code', 'check_in_date', 'check_out_date']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Extract search parameters
        city_code = data['city_code']
        check_in_date = data['check_in_date']
        check_out_date = data['check_out_date']
        adults = data.get('adults', 1)
        rooms = data.get('rooms', 1)
        currency = data.get('currency', 'USD')
        radius = data.get('radius', 5)
        radius_unit = data.get('radius_unit', 'KM')
        
        # Search hotels using Amadeus API
        hotel_results = amadeus.search_hotels_by_city(
            city_code=city_code,
            check_in_date=check_in_date,
            check_out_date=check_out_date,
            adults=adults,
            rooms=rooms,
            currency=currency,
            radius=radius,
            radius_unit=radius_unit
        )
        
        if not hotel_results:
            return jsonify({'error': 'Failed to search hotels'}), 500
        
        return jsonify(hotel_results), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hotels_bp.route('/offers', methods=['POST'])
def get_hotel_offers():
    """Get hotel offers by hotel IDs"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['hotel_ids', 'check_in_date', 'check_out_date']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        hotel_ids = data['hotel_ids']
        check_in_date = data['check_in_date']
        check_out_date = data['check_out_date']
        adults = data.get('adults', 1)
        rooms = data.get('rooms', 1)
        currency = data.get('currency', 'USD')
        
        # Get hotel offers from Amadeus
        offers_result = amadeus.search_hotel_offers(
            hotel_ids=hotel_ids,
            check_in_date=check_in_date,
            check_out_date=check_out_date,
            adults=adults,
            rooms=rooms,
            currency=currency
        )
        
        if not offers_result:
            return jsonify({'error': 'Failed to get hotel offers'}), 500
        
        return jsonify(offers_result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hotels_bp.route('/ratings', methods=['POST'])
def get_hotel_ratings():
    """Get hotel ratings and reviews"""
    try:
        data = request.get_json()
        
        if 'hotel_ids' not in data:
            return jsonify({'error': 'Missing hotel_ids'}), 400
        
        hotel_ids = data['hotel_ids']
        
        # Get hotel ratings from Amadeus
        ratings_result = amadeus.get_hotel_ratings(hotel_ids)
        
        if not ratings_result:
            return jsonify({'error': 'Failed to get hotel ratings'}), 500
        
        return jsonify(ratings_result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hotels_bp.route('/book', methods=['POST'])
def book_hotel():
    """Book a hotel"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['user_id', 'hotel_offer', 'guests']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        user_id = data['user_id']
        hotel_offer = data['hotel_offer']
        guests = data['guests']
        
        # Extract hotel details from offer
        hotel_data = hotel_offer.get('hotel', {})
        offers = hotel_offer.get('offers', [])
        
        if not offers:
            return jsonify({'error': 'No offers found in hotel data'}), 400
        
        offer = offers[0]  # Take the first offer
        price_data = offer.get('price', {})
        room_data = offer.get('room', {})
        
        # Calculate total amount
        total_amount = float(price_data.get('total', 0))
        currency = price_data.get('currency', 'USD')
        
        # Create booking record
        booking = Booking(
            user_id=user_id,
            booking_type='hotel',
            total_amount=total_amount,
            currency=currency,
            booking_status='pending',
            payment_status='pending'
        )
        
        db.session.add(booking)
        db.session.flush()  # Get the booking_id
        
        # Add hotel details
        check_in_date = datetime.strptime(offer.get('checkInDate', ''), '%Y-%m-%d').date()
        check_out_date = datetime.strptime(offer.get('checkOutDate', ''), '%Y-%m-%d').date()
        nights = (check_out_date - check_in_date).days
        price_per_night = total_amount / nights if nights > 0 else total_amount
        
        hotel_booking = Hotel(
            booking_id=booking.booking_id,
            amadeus_hotel_id=hotel_data.get('hotelId', ''),
            hotel_name=hotel_data.get('name', ''),
            city=hotel_data.get('address', {}).get('cityName', ''),
            country=hotel_data.get('address', {}).get('countryCode', ''),
            check_in_date=check_in_date,
            check_out_date=check_out_date,
            number_of_rooms=offer.get('roomQuantity', 1),
            number_of_guests=len(guests),
            price_per_night=price_per_night,
            total_hotel_price=total_amount,
            currency=currency,
            rating=hotel_data.get('rating')
        )
        
        db.session.add(hotel_booking)
        
        # Attempt to create the actual booking with Amadeus
        # Note: This would require production API access and proper payment data
        # payments = data.get('payments', [])
        # rooms = data.get('rooms', [])
        # amadeus_booking = amadeus.book_hotel(offer.get('id'), guests, payments, rooms)
        
        # For now, we'll simulate a successful booking
        booking.booking_status = 'confirmed'
        
        db.session.commit()
        
        return jsonify({
            'booking_id': booking.booking_id,
            'status': 'confirmed',
            'total_amount': float(booking.total_amount),
            'currency': booking.currency,
            'hotel_name': hotel_booking.hotel_name,
            'check_in_date': hotel_booking.check_in_date.isoformat(),
            'check_out_date': hotel_booking.check_out_date.isoformat(),
            'message': 'Hotel booking created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@hotels_bp.route('/search-by-location', methods=['GET'])
def search_hotels_by_location():
    """Search hotels by geographic coordinates"""
    try:
        latitude = request.args.get('latitude')
        longitude = request.args.get('longitude')
        check_in_date = request.args.get('check_in_date')
        check_out_date = request.args.get('check_out_date')
        
        if not all([latitude, longitude, check_in_date, check_out_date]):
            return jsonify({'error': 'Missing required parameters'}), 400
        
        # This would require a different Amadeus endpoint for geographic search
        # For now, return a placeholder response
        return jsonify({
            'message': 'Geographic hotel search not implemented yet',
            'parameters': {
                'latitude': latitude,
                'longitude': longitude,
                'check_in_date': check_in_date,
                'check_out_date': check_out_date
            }
        }), 501
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hotels_bp.route('/autocomplete', methods=['GET'])
def hotel_name_autocomplete():
    """Hotel name autocomplete for search"""
    try:
        keyword = request.args.get('keyword')
        if not keyword:
            return jsonify({'error': 'Missing keyword parameter'}), 400
        
        # This would use Amadeus Hotel Name Autocomplete API
        # For now, return a placeholder response
        return jsonify({
            'message': 'Hotel autocomplete not implemented yet',
            'keyword': keyword
        }), 501
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

