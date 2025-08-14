from src.models.user import db
from datetime import datetime
import uuid

class Booking(db.Model):
    __tablename__ = 'bookings'
    
    booking_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.user_id'), nullable=False)
    booking_type = db.Column(db.String(50), nullable=False)  # 'flight' or 'hotel'
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(5), nullable=False)
    booking_status = db.Column(db.String(50), nullable=False, default='pending')
    payment_status = db.Column(db.String(50), nullable=False, default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='bookings', foreign_keys=[user_id])
    flights = db.relationship('Flight', backref='booking', cascade='all, delete-orphan')
    hotels = db.relationship('Hotel', backref='booking', cascade='all, delete-orphan')
    passengers = db.relationship('Passenger', backref='booking', cascade='all, delete-orphan')
    payments = db.relationship('Payment', backref='booking', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='booking', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'booking_id': self.booking_id,
            'user_id': self.user_id,
            'booking_type': self.booking_type,
            'total_amount': float(self.total_amount),
            'currency': self.currency,
            'booking_status': self.booking_status,
            'payment_status': self.payment_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Flight(db.Model):
    __tablename__ = 'flights'
    
    flight_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    booking_id = db.Column(db.String(36), db.ForeignKey('bookings.booking_id'), nullable=False)
    amadeus_offer_id = db.Column(db.String(255), nullable=False)
    airline_code = db.Column(db.String(10), nullable=False)
    flight_number = db.Column(db.String(10), nullable=False)
    departure_airport = db.Column(db.String(10), nullable=False)
    arrival_airport = db.Column(db.String(10), nullable=False)
    departure_time = db.Column(db.DateTime, nullable=False)
    arrival_time = db.Column(db.DateTime, nullable=False)
    duration = db.Column(db.String(20))
    price = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(5), nullable=False)
    cabin_class = db.Column(db.String(50))
    number_of_stops = db.Column(db.Integer, default=0)
    
    def to_dict(self):
        return {
            'flight_id': self.flight_id,
            'booking_id': self.booking_id,
            'amadeus_offer_id': self.amadeus_offer_id,
            'airline_code': self.airline_code,
            'flight_number': self.flight_number,
            'departure_airport': self.departure_airport,
            'arrival_airport': self.arrival_airport,
            'departure_time': self.departure_time.isoformat() if self.departure_time else None,
            'arrival_time': self.arrival_time.isoformat() if self.arrival_time else None,
            'duration': self.duration,
            'price': float(self.price),
            'currency': self.currency,
            'cabin_class': self.cabin_class,
            'number_of_stops': self.number_of_stops
        }

class Passenger(db.Model):
    __tablename__ = 'passengers'
    
    passenger_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    booking_id = db.Column(db.String(36), db.ForeignKey('bookings.booking_id'), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10))
    nationality = db.Column(db.String(100))
    passport_number = db.Column(db.String(50))
    issuing_country = db.Column(db.String(5))
    expiry_date = db.Column(db.Date)
    
    def to_dict(self):
        return {
            'passenger_id': self.passenger_id,
            'booking_id': self.booking_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'gender': self.gender,
            'nationality': self.nationality,
            'passport_number': self.passport_number,
            'issuing_country': self.issuing_country,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None
        }

class Hotel(db.Model):
    __tablename__ = 'hotels'
    
    hotel_booking_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    booking_id = db.Column(db.String(36), db.ForeignKey('bookings.booking_id'), nullable=False)
    amadeus_hotel_id = db.Column(db.String(255), nullable=False)
    hotel_name = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    check_in_date = db.Column(db.Date, nullable=False)
    check_out_date = db.Column(db.Date, nullable=False)
    number_of_rooms = db.Column(db.Integer, nullable=False, default=1)
    number_of_guests = db.Column(db.Integer, nullable=False, default=1)
    price_per_night = db.Column(db.Numeric(10, 2), nullable=False)
    total_hotel_price = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(5), nullable=False)
    rating = db.Column(db.Numeric(2, 1))
    
    def to_dict(self):
        return {
            'hotel_booking_id': self.hotel_booking_id,
            'booking_id': self.booking_id,
            'amadeus_hotel_id': self.amadeus_hotel_id,
            'hotel_name': self.hotel_name,
            'city': self.city,
            'country': self.country,
            'check_in_date': self.check_in_date.isoformat() if self.check_in_date else None,
            'check_out_date': self.check_out_date.isoformat() if self.check_out_date else None,
            'number_of_rooms': self.number_of_rooms,
            'number_of_guests': self.number_of_guests,
            'price_per_night': float(self.price_per_night),
            'total_hotel_price': float(self.total_hotel_price),
            'currency': self.currency,
            'rating': float(self.rating) if self.rating else None
        }

class Payment(db.Model):
    __tablename__ = 'payments'
    
    payment_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    booking_id = db.Column(db.String(36), db.ForeignKey('bookings.booking_id'), nullable=False)
    payment_gateway = db.Column(db.String(50), nullable=False)  # 'stripe', 'paypal', 'flutterwave'
    transaction_id = db.Column(db.String(255), unique=True, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(5), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'payment_id': self.payment_id,
            'booking_id': self.booking_id,
            'payment_gateway': self.payment_gateway,
            'transaction_id': self.transaction_id,
            'amount': float(self.amount),
            'currency': self.currency,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    notification_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    booking_id = db.Column(db.String(36), db.ForeignKey('bookings.booking_id'), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.user_id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    provider = db.Column(db.String(50), nullable=False)  # 'twilio', 'africas_talking'
    status = db.Column(db.String(50), nullable=False, default='pending')
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='notifications')
    
    def to_dict(self):
        return {
            'notification_id': self.notification_id,
            'booking_id': self.booking_id,
            'user_id': self.user_id,
            'message': self.message,
            'phone_number': self.phone_number,
            'provider': self.provider,
            'status': self.status,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None
        }

