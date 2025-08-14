from flask import Blueprint, request, jsonify
from src.services.amadeus_service import AmadeusService
from src.services.test_service import TestAmadeusService
from src.models.user import db
from src.models.booking import Booking, Flight, Passenger
from datetime import datetime
import uuid
import os

flights_bp = Blueprint('flights', __name__)

# Initialize the service
def get_amadeus_service():
    """Get the appropriate Amadeus service (real or test)"""
    if os.getenv('AMADEUS_CLIENT_ID') and os.getenv('AMADEUS_CLIENT_SECRET'):
        return AmadeusService()
    else:
        return TestAmadeusService()

@flights_bp.route('/search', methods=['POST'])
def search_flights():
    """Search for flights"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['origin', 'destination', 'departure_date']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Extract search parameters
        origin = data['origin']
        destination = data['destination']
        departure_date = data['departure_date']
        return_date = data.get('return_date')
        adults = data.get('adults', 1)
        children = data.get('children', 0)
        infants = data.get('infants', 0)
        travel_class = data.get('travel_class', 'ECONOMY')
        currency = data.get('currency', 'USD')
        max_results = data.get('max_results', 50)
        
        # Search flights using Amadeus API or test service
        amadeus = get_amadeus_service()
        
        flight_results = amadeus.search_flights(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            adults=adults,
            children=children,
            infants=infants,
            travel_class=travel_class,
            currency=currency,
            max_results=max_results
        )
        
        return jsonify(flight_results), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flights_bp.route('/price', methods=['POST'])
def get_flight_price():
    """Get confirmed pricing for selected flight offers"""
    try:
        data = request.get_json()
        
        if 'flight_offers' not in data:
            return jsonify({'error': 'Missing flight_offers'}), 400
        
        flight_offers = data['flight_offers']
        amadeus = get_amadeus_service()
        
        # Get confirmed pricing from Amadeus
        if hasattr(amadeus, 'get_flight_price'):
            pricing_result = amadeus.get_flight_price(flight_offers)
        else:
            # For test service, return the same offers with confirmed pricing
            pricing_result = {'data': {'flightOffers': flight_offers}}
        
        if not pricing_result:
            return jsonify({'error': 'Failed to get flight pricing'}), 500
        
        return jsonify(pricing_result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flights_bp.route('/book', methods=['POST'])
def book_flight():
    """Book a flight"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['user_id', 'flight_offers', 'travelers', 'contacts']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        user_id = data['user_id']
        flight_offers = data['flight_offers']
        travelers = data['travelers']
        contacts = data['contacts']
        
        # Create booking record
        total_amount = 0
        currency = 'USD'
        
        # Calculate total amount from flight offers
        if 'data' in flight_offers and 'flightOffers' in flight_offers['data']:
            for offer in flight_offers['data']['flightOffers']:
                if 'price' in offer:
                    total_amount += float(offer['price']['total'])
                    currency = offer['price']['currency']
        
        # Create booking in database
        booking = Booking(
            user_id=user_id,
            booking_type='flight',
            total_amount=total_amount,
            currency=currency,
            booking_status='pending',
            payment_status='pending'
        )
        
        db.session.add(booking)
        db.session.flush()  # Get the booking_id
        
        # Add flight details
        if 'data' in flight_offers and 'flightOffers' in flight_offers['data']:
            for offer in flight_offers['data']['flightOffers']:
                for itinerary in offer.get('itineraries', []):
                    for segment in itinerary.get('segments', []):
                        flight = Flight(
                            booking_id=booking.booking_id,
                            amadeus_offer_id=offer.get('id', ''),
                            airline_code=segment.get('carrierCode', ''),
                            flight_number=segment.get('number', ''),
                            departure_airport=segment.get('departure', {}).get('iataCode', ''),
                            arrival_airport=segment.get('arrival', {}).get('iataCode', ''),
                            departure_time=datetime.fromisoformat(segment.get('departure', {}).get('at', '').replace('Z', '+00:00')),
                            arrival_time=datetime.fromisoformat(segment.get('arrival', {}).get('at', '').replace('Z', '+00:00')),
                            duration=segment.get('duration', ''),
                            price=float(offer['price']['total']) / len(offer.get('itineraries', [1])),  # Distribute price across segments
                            currency=offer['price']['currency'],
                            cabin_class=segment.get('cabin', ''),
                            number_of_stops=segment.get('numberOfStops', 0)
                        )
                        db.session.add(flight)
        
        # Add passenger details
        for traveler in travelers:
            passenger = Passenger(
                booking_id=booking.booking_id,
                first_name=traveler.get('name', {}).get('firstName', ''),
                last_name=traveler.get('name', {}).get('lastName', ''),
                date_of_birth=datetime.strptime(traveler.get('dateOfBirth', ''), '%Y-%m-%d').date(),
                gender=traveler.get('gender', ''),
                nationality=traveler.get('documents', [{}])[0].get('nationality', '') if traveler.get('documents') else '',
                passport_number=traveler.get('documents', [{}])[0].get('number', '') if traveler.get('documents') else '',
                issuing_country=traveler.get('documents', [{}])[0].get('issuanceCountry', '') if traveler.get('documents') else '',
                expiry_date=datetime.strptime(traveler.get('documents', [{}])[0].get('expiryDate', ''), '%Y-%m-%d').date() if traveler.get('documents') and traveler.get('documents', [{}])[0].get('expiryDate') else None
            )
            db.session.add(passenger)
        
        # Attempt to create the actual booking with Amadeus
        # Note: This would require production API access and proper traveler data
        # amadeus_booking = amadeus.create_flight_order(flight_offers, travelers, contacts)
        
        # For now, we'll simulate a successful booking
        booking.booking_status = 'confirmed'
        
        db.session.commit()
        
        return jsonify({
            'booking_id': booking.booking_id,
            'status': 'confirmed',
            'total_amount': float(booking.total_amount),
            'currency': booking.currency,
            'message': 'Flight booking created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@flights_bp.route('/status/<flight_number>/<departure_date>', methods=['GET'])
def get_flight_status(flight_number, departure_date):
    """Get real-time flight status"""
    try:
        status_result = amadeus.get_flight_status(flight_number, departure_date)
        
        if not status_result:
            return jsonify({'error': 'Failed to get flight status'}), 500
        
        return jsonify(status_result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flights_bp.route('/airports/search', methods=['GET'])
def search_airports():
    """Search for airports by keyword"""
    try:
        keyword = request.args.get('keyword')
        if not keyword:
            return jsonify({'error': 'Missing keyword parameter'}), 400
        
        airports_result = amadeus.search_airports(keyword)
        
        if not airports_result:
            return jsonify({'error': 'Failed to search airports'}), 500
        
        return jsonify(airports_result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@flights_bp.route('/airlines/<airline_code>', methods=['GET'])
def get_airline_info(airline_code):
    """Get airline information"""
    try:
        airline_result = amadeus.get_airline_info(airline_code)
        
        if not airline_result:
            return jsonify({'error': 'Failed to get airline information'}), 500
        
        return jsonify(airline_result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

