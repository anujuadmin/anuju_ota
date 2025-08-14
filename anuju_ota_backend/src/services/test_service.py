"""
Test service to simulate Amadeus API responses for development and testing
This service provides mock data when actual Amadeus API credentials are not available
"""

import json
from datetime import datetime, timedelta
import random

class TestAmadeusService:
    """Mock Amadeus service for testing and development"""
    
    def __init__(self):
        self.mock_data_enabled = True
    
    def search_flights(self, origin, destination, departure_date, return_date=None, adults=1, children=0, infants=0, travel_class='ECONOMY', currency='USD', max_results=50):
        """Mock flight search results"""
        
        # Generate mock flight offers
        offers = []
        airlines = ['AA', 'BA', 'LH', 'AF', 'KL', 'DL', 'UA', 'EK']
        
        for i in range(min(max_results, 10)):  # Limit to 10 mock results
            airline = random.choice(airlines)
            flight_number = f"{airline}{random.randint(100, 9999)}"
            
            # Generate departure and arrival times
            dep_time = datetime.strptime(departure_date, '%Y-%m-%d') + timedelta(hours=random.randint(6, 22), minutes=random.choice([0, 15, 30, 45]))
            arr_time = dep_time + timedelta(hours=random.randint(2, 12), minutes=random.randint(0, 59))
            
            # Generate price
            base_price = random.randint(200, 1500)
            if travel_class == 'BUSINESS':
                base_price *= 3
            elif travel_class == 'FIRST':
                base_price *= 5
            
            offer = {
                "type": "flight-offer",
                "id": f"mock-offer-{i+1}",
                "source": "GDS",
                "instantTicketingRequired": False,
                "nonHomogeneous": False,
                "oneWay": return_date is None,
                "lastTicketingDate": (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
                "numberOfBookableSeats": random.randint(1, 9),
                "itineraries": [
                    {
                        "duration": f"PT{random.randint(2, 12)}H{random.randint(0, 59)}M",
                        "segments": [
                            {
                                "departure": {
                                    "iataCode": origin,
                                    "terminal": str(random.randint(1, 4)),
                                    "at": dep_time.isoformat()
                                },
                                "arrival": {
                                    "iataCode": destination,
                                    "terminal": str(random.randint(1, 4)),
                                    "at": arr_time.isoformat()
                                },
                                "carrierCode": airline,
                                "number": str(random.randint(100, 9999)),
                                "aircraft": {
                                    "code": random.choice(["320", "737", "777", "350", "380"])
                                },
                                "operating": {
                                    "carrierCode": airline
                                },
                                "duration": f"PT{random.randint(2, 12)}H{random.randint(0, 59)}M",
                                "id": str(i+1),
                                "numberOfStops": 0,
                                "blacklistedInEU": False
                            }
                        ]
                    }
                ],
                "price": {
                    "currency": currency,
                    "total": str(base_price),
                    "base": str(base_price - 50),
                    "fees": [
                        {
                            "amount": "50.00",
                            "type": "SUPPLIER"
                        }
                    ],
                    "grandTotal": str(base_price)
                },
                "pricingOptions": {
                    "fareType": ["PUBLISHED"],
                    "includedCheckedBagsOnly": True
                },
                "validatingAirlineCodes": [airline],
                "travelerPricings": [
                    {
                        "travelerId": "1",
                        "fareOption": "STANDARD",
                        "travelerType": "ADULT",
                        "price": {
                            "currency": currency,
                            "total": str(base_price),
                            "base": str(base_price - 50)
                        }
                    }
                ]
            }
            
            # Add return flight if round trip
            if return_date:
                return_dep_time = datetime.strptime(return_date, '%Y-%m-%d') + timedelta(hours=random.randint(6, 22), minutes=random.choice([0, 15, 30, 45]))
                return_arr_time = return_dep_time + timedelta(hours=random.randint(2, 12), minutes=random.randint(0, 59))
                
                return_segment = {
                    "departure": {
                        "iataCode": destination,
                        "terminal": str(random.randint(1, 4)),
                        "at": return_dep_time.isoformat()
                    },
                    "arrival": {
                        "iataCode": origin,
                        "terminal": str(random.randint(1, 4)),
                        "at": return_arr_time.isoformat()
                    },
                    "carrierCode": airline,
                    "number": str(random.randint(100, 9999)),
                    "aircraft": {
                        "code": random.choice(["320", "737", "777", "350", "380"])
                    },
                    "operating": {
                        "carrierCode": airline
                    },
                    "duration": f"PT{random.randint(2, 12)}H{random.randint(0, 59)}M",
                    "id": str(i+2),
                    "numberOfStops": 0,
                    "blacklistedInEU": False
                }
                
                offer["itineraries"].append({
                    "duration": f"PT{random.randint(2, 12)}H{random.randint(0, 59)}M",
                    "segments": [return_segment]
                })
            
            offers.append(offer)
        
        return {
            "meta": {
                "count": len(offers),
                "links": {
                    "self": "https://test.api.amadeus.com/v2/shopping/flight-offers"
                }
            },
            "data": offers
        }
    
    def search_hotels_by_city(self, city_code, check_in_date, check_out_date, adults=1, rooms=1, currency='USD', radius=5, radius_unit='KM'):
        """Mock hotel search results"""
        
        hotel_names = [
            "Grand Hotel Palace", "City Center Inn", "Luxury Resort & Spa", "Business Hotel",
            "Boutique Hotel", "Airport Hotel", "Historic Hotel", "Modern Suites",
            "Budget Inn", "Premium Hotel & Conference Center"
        ]
        
        hotels = []
        
        for i in range(10):  # Generate 10 mock hotels
            check_in = datetime.strptime(check_in_date, '%Y-%m-%d')
            check_out = datetime.strptime(check_out_date, '%Y-%m-%d')
            nights = (check_out - check_in).days
            
            base_price_per_night = random.randint(50, 500)
            total_price = base_price_per_night * nights * rooms
            
            hotel = {
                "type": "hotel-offers",
                "hotel": {
                    "type": "hotel",
                    "hotelId": f"MOCK{city_code}{i+1:03d}",
                    "chainCode": random.choice(["HI", "AC", "MC", "RT", "IH"]),
                    "dupeId": f"{i+1}",
                    "name": random.choice(hotel_names),
                    "rating": random.randint(3, 5),
                    "cityCode": city_code,
                    "latitude": round(random.uniform(-90, 90), 6),
                    "longitude": round(random.uniform(-180, 180), 6),
                    "hotelDistance": {
                        "distance": round(random.uniform(0.1, 10.0), 1),
                        "distanceUnit": "KM"
                    },
                    "address": {
                        "lines": [f"{random.randint(1, 999)} Main Street"],
                        "postalCode": f"{random.randint(10000, 99999)}",
                        "cityName": city_code,
                        "countryCode": "US"
                    },
                    "contact": {
                        "phone": f"+1-{random.randint(100, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
                    },
                    "description": {
                        "lang": "en",
                        "text": f"A comfortable {random.choice(['business', 'leisure', 'luxury', 'budget'])} hotel in the heart of {city_code}."
                    },
                    "amenities": random.sample([
                        "WIFI", "PARKING", "POOL", "FITNESS_CENTER", "SPA", "RESTAURANT",
                        "BAR", "ROOM_SERVICE", "CONCIERGE", "BUSINESS_CENTER", "PET_FRIENDLY"
                    ], random.randint(3, 8))
                },
                "offers": [
                    {
                        "id": f"mock-hotel-offer-{i+1}",
                        "checkInDate": check_in_date,
                        "checkOutDate": check_out_date,
                        "rateCode": "RAC",
                        "rateFamilyEstimated": {
                            "code": "PRO",
                            "type": "P"
                        },
                        "room": {
                            "type": random.choice(["STANDARD", "DELUXE", "SUITE", "JUNIOR_SUITE"]),
                            "typeEstimated": {
                                "category": random.choice(["STANDARD_ROOM", "SUPERIOR_ROOM", "DELUXE_ROOM", "SUITE"]),
                                "beds": random.randint(1, 2),
                                "bedType": random.choice(["KING", "QUEEN", "TWIN"])
                            },
                            "description": {
                                "text": f"Comfortable {random.choice(['standard', 'deluxe', 'luxury'])} room with modern amenities"
                            }
                        },
                        "guests": {
                            "adults": adults
                        },
                        "price": {
                            "currency": currency,
                            "base": str(total_price - 20),
                            "total": str(total_price),
                            "taxes": [
                                {
                                    "amount": "20.00",
                                    "currency": currency,
                                    "code": "TOTAL_TAX",
                                    "percentage": "10.00",
                                    "included": True,
                                    "description": "TAX",
                                    "pricingFrequency": "PER_STAY",
                                    "pricingMode": "PER_PRODUCT"
                                }
                            ]
                        },
                        "policies": {
                            "paymentType": "guarantee",
                            "cancellation": {
                                "type": "FULL_STAY"
                            }
                        },
                        "self": f"https://test.api.amadeus.com/v3/shopping/hotel-offers/mock-hotel-offer-{i+1}"
                    }
                ],
                "self": f"https://test.api.amadeus.com/v3/shopping/hotel-offers?hotelIds=MOCK{city_code}{i+1:03d}"
            }
            
            hotels.append(hotel)
        
        return {
            "data": hotels
        }
    
    def search_airports(self, keyword, subtype='AIRPORT'):
        """Mock airport search results"""
        
        # Common airports for testing
        airports = [
            {"iataCode": "JFK", "name": "John F Kennedy International Airport", "cityName": "New York", "countryCode": "US"},
            {"iataCode": "LAX", "name": "Los Angeles International Airport", "cityName": "Los Angeles", "countryCode": "US"},
            {"iataCode": "LHR", "name": "London Heathrow Airport", "cityName": "London", "countryCode": "GB"},
            {"iataCode": "CDG", "name": "Charles de Gaulle Airport", "cityName": "Paris", "countryCode": "FR"},
            {"iataCode": "DXB", "name": "Dubai International Airport", "cityName": "Dubai", "countryCode": "AE"},
            {"iataCode": "NRT", "name": "Narita International Airport", "cityName": "Tokyo", "countryCode": "JP"},
            {"iataCode": "SIN", "name": "Singapore Changi Airport", "cityName": "Singapore", "countryCode": "SG"},
            {"iataCode": "SYD", "name": "Sydney Kingsford Smith Airport", "cityName": "Sydney", "countryCode": "AU"},
            {"iataCode": "FRA", "name": "Frankfurt Airport", "cityName": "Frankfurt", "countryCode": "DE"},
            {"iataCode": "AMS", "name": "Amsterdam Airport Schiphol", "cityName": "Amsterdam", "countryCode": "NL"}
        ]
        
        # Filter airports based on keyword
        filtered_airports = []
        keyword_lower = keyword.lower()
        
        for airport in airports:
            if (keyword_lower in airport["iataCode"].lower() or 
                keyword_lower in airport["name"].lower() or 
                keyword_lower in airport["cityName"].lower()):
                
                filtered_airports.append({
                    "type": "location",
                    "subType": subtype,
                    "name": airport["name"],
                    "detailedName": f"{airport['name']}, {airport['cityName']}, {airport['countryCode']}",
                    "id": airport["iataCode"],
                    "self": {
                        "href": f"https://test.api.amadeus.com/v1/reference-data/locations/{airport['iataCode']}",
                        "methods": ["GET"]
                    },
                    "timeZoneOffset": "+00:00",
                    "iataCode": airport["iataCode"],
                    "geoCode": {
                        "latitude": round(random.uniform(-90, 90), 6),
                        "longitude": round(random.uniform(-180, 180), 6)
                    },
                    "address": {
                        "cityName": airport["cityName"],
                        "countryName": airport["countryCode"],
                        "countryCode": airport["countryCode"],
                        "regionCode": airport["countryCode"]
                    },
                    "analytics": {
                        "travelers": {
                            "score": random.randint(1, 100)
                        }
                    }
                })
        
        return {
            "meta": {
                "count": len(filtered_airports),
                "links": {
                    "self": f"https://test.api.amadeus.com/v1/reference-data/locations?keyword={keyword}&subType={subtype}"
                }
            },
            "data": filtered_airports
        }
    
    def get_airline_info(self, airline_code):
        """Mock airline information"""
        
        airlines = {
            "AA": {"businessName": "American Airlines", "commonName": "American"},
            "BA": {"businessName": "British Airways", "commonName": "British Airways"},
            "LH": {"businessName": "Deutsche Lufthansa AG", "commonName": "Lufthansa"},
            "AF": {"businessName": "Air France", "commonName": "Air France"},
            "KL": {"businessName": "KLM Royal Dutch Airlines", "commonName": "KLM"},
            "DL": {"businessName": "Delta Air Lines", "commonName": "Delta"},
            "UA": {"businessName": "United Airlines", "commonName": "United"},
            "EK": {"businessName": "Emirates", "commonName": "Emirates"}
        }
        
        if airline_code in airlines:
            return {
                "meta": {
                    "count": 1,
                    "links": {
                        "self": f"https://test.api.amadeus.com/v1/reference-data/airlines?airlineCodes={airline_code}"
                    }
                },
                "data": [
                    {
                        "type": "airline",
                        "iataCode": airline_code,
                        "icaoCode": airline_code + "A",
                        "businessName": airlines[airline_code]["businessName"],
                        "commonName": airlines[airline_code]["commonName"]
                    }
                ]
            }
        else:
            return {
                "meta": {
                    "count": 0,
                    "links": {
                        "self": f"https://test.api.amadeus.com/v1/reference-data/airlines?airlineCodes={airline_code}"
                    }
                },
                "data": []
            }

