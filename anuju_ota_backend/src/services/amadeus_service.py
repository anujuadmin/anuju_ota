import os
import requests
from datetime import datetime, timedelta
import json

class AmadeusService:
    def __init__(self):
        self.client_id = os.getenv('AMADEUS_CLIENT_ID')
        self.client_secret = os.getenv('AMADEUS_CLIENT_SECRET')
        self.base_url = os.getenv('AMADEUS_BASE_URL', 'https://api.amadeus.com')
        self.access_token = None
        self.token_expires_at = None
    
    def get_access_token(self):
        """Get or refresh the Amadeus API access token"""
        if self.access_token and self.token_expires_at and datetime.now() < self.token_expires_at:
            return self.access_token
        
        url = f"{self.base_url}/v1/security/oauth2/token"
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        data = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret
        }
        
        try:
            response = requests.post(url, headers=headers, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data['access_token']
            expires_in = token_data.get('expires_in', 1799)  # Default to 30 minutes
            self.token_expires_at = datetime.now() + timedelta(seconds=expires_in - 60)  # Refresh 1 minute early
            
            return self.access_token
        except requests.exceptions.RequestException as e:
            print(f"Error getting access token: {e}")
            return None
    
    def make_request(self, endpoint, params=None, method='GET'):
        """Make authenticated request to Amadeus API"""
        token = self.get_access_token()
        if not token:
            return None
        
        url = f"{self.base_url}{endpoint}"
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, headers=headers, json=params)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request to {endpoint}: {e}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            return None
    
    # Flight Search Methods
    def search_flights(self, origin, destination, departure_date, return_date=None, adults=1, children=0, infants=0, travel_class='ECONOMY', currency='USD', max_results=50):
        """Search for flights using Amadeus Flight Offers Search API"""
        endpoint = '/v2/shopping/flight-offers'
        
        params = {
            'originLocationCode': origin,
            'destinationLocationCode': destination,
            'departureDate': departure_date,
            'adults': adults,
            'currencyCode': currency,
            'max': max_results
        }
        
        if return_date:
            params['returnDate'] = return_date
        
        if children > 0:
            params['children'] = children
        
        if infants > 0:
            params['infants'] = infants
        
        if travel_class != 'ECONOMY':
            params['travelClass'] = travel_class
        
        return self.make_request(endpoint, params)
    
    def get_flight_price(self, flight_offers):
        """Get confirmed pricing for selected flight offers"""
        endpoint = '/v1/shopping/flight-offers/pricing'
        
        data = {
            'data': {
                'type': 'flight-offers-pricing',
                'flightOffers': flight_offers
            }
        }
        
        return self.make_request(endpoint, data, method='POST')
    
    def create_flight_order(self, flight_offers, travelers, contacts):
        """Create a flight booking order"""
        endpoint = '/v1/booking/flight-orders'
        
        data = {
            'data': {
                'type': 'flight-order',
                'flightOffers': flight_offers,
                'travelers': travelers,
                'contacts': contacts
            }
        }
        
        return self.make_request(endpoint, data, method='POST')
    
    def get_flight_status(self, flight_number, scheduled_departure_date):
        """Get real-time flight status"""
        endpoint = '/v2/schedule/flights'
        
        params = {
            'carrierCode': flight_number[:2],  # First 2 characters are airline code
            'flightNumber': flight_number[2:],  # Rest is flight number
            'scheduledDepartureDate': scheduled_departure_date
        }
        
        return self.make_request(endpoint, params)
    
    # Airport and Location Methods
    def search_airports(self, keyword, subtype='AIRPORT'):
        """Search for airports by keyword"""
        endpoint = '/v1/reference-data/locations'
        
        params = {
            'keyword': keyword,
            'subType': subtype
        }
        
        return self.make_request(endpoint, params)
    
    # Hotel Search Methods
    def search_hotels_by_city(self, city_code, check_in_date, check_out_date, adults=1, rooms=1, currency='USD', radius=5, radius_unit='KM'):
        """Search for hotels by city"""
        endpoint = '/v1/reference-data/locations/hotels/by-city'
        
        params = {
            'cityCode': city_code,
            'radius': radius,
            'radiusUnit': radius_unit
        }
        
        hotel_ids_response = self.make_request(endpoint, params)
        
        if not hotel_ids_response or 'data' not in hotel_ids_response:
            return None
        
        # Extract hotel IDs (limit to first 20 for performance)
        hotel_ids = [hotel['hotelId'] for hotel in hotel_ids_response['data'][:20]]
        
        # Search for hotel offers
        return self.search_hotel_offers(hotel_ids, check_in_date, check_out_date, adults, rooms, currency)
    
    def search_hotel_offers(self, hotel_ids, check_in_date, check_out_date, adults=1, rooms=1, currency='USD'):
        """Search for hotel offers by hotel IDs"""
        endpoint = '/v3/shopping/hotel-offers'
        
        params = {
            'hotelIds': ','.join(hotel_ids),
            'checkInDate': check_in_date,
            'checkOutDate': check_out_date,
            'adults': adults,
            'roomQuantity': rooms,
            'currency': currency
        }
        
        return self.make_request(endpoint, params)
    
    def get_hotel_ratings(self, hotel_ids):
        """Get hotel ratings and reviews"""
        endpoint = '/v2/e-reputation/hotel-sentiments'
        
        params = {
            'hotelIds': ','.join(hotel_ids) if isinstance(hotel_ids, list) else hotel_ids
        }
        
        return self.make_request(endpoint, params)
    
    def book_hotel(self, offer_id, guests, payments, rooms):
        """Book a hotel room"""
        endpoint = '/v1/booking/hotel-bookings'
        
        data = {
            'data': {
                'offerId': offer_id,
                'guests': guests,
                'payments': payments,
                'rooms': rooms
            }
        }
        
        return self.make_request(endpoint, data, method='POST')
    
    # Utility Methods
    def get_airline_info(self, airline_code):
        """Get airline information by IATA code"""
        endpoint = '/v1/reference-data/airlines'
        
        params = {
            'airlineCodes': airline_code
        }
        
        return self.make_request(endpoint, params)
    
    def get_airport_info(self, airport_code):
        """Get airport information by IATA code"""
        endpoint = '/v1/reference-data/locations'
        
        params = {
            'keyword': airport_code,
            'subType': 'AIRPORT'
        }
        
        return self.make_request(endpoint, params)

