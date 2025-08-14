"""
SMS service for sending notifications via Twilio and Africa's Talking
Provides redundancy for African numbers with Africa's Talking as backup
"""

import os
from twilio.rest import Client
import requests
import json
from datetime import datetime

class SMSService:
    """Unified SMS service with multiple providers"""
    
    def __init__(self):
        # Twilio configuration
        self.twilio_account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.twilio_auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.twilio_phone_number = os.getenv('TWILIO_PHONE_NUMBER')
        
        # Initialize Twilio client
        if self.twilio_account_sid and self.twilio_auth_token:
            self.twilio_client = Client(self.twilio_account_sid, self.twilio_auth_token)
        else:
            self.twilio_client = None
        
        # Africa's Talking configuration
        self.africastalking_username = os.getenv('AFRICASTALKING_USERNAME')
        self.africastalking_api_key = os.getenv('AFRICASTALKING_API_KEY')
        self.africastalking_sender_id = os.getenv('AFRICASTALKING_SENDER_ID', 'ANUJU')
        self.africastalking_base_url = "https://api.africastalking.com/version1"
        
        # African country codes for routing
        self.african_country_codes = [
            '+234',  # Nigeria
            '+254',  # Kenya
            '+256',  # Uganda
            '+255',  # Tanzania
            '+27',   # South Africa
            '+233',  # Ghana
            '+237',  # Cameroon
            '+225',  # Ivory Coast
            '+221',  # Senegal
            '+223',  # Mali
            '+226',  # Burkina Faso
            '+227',  # Niger
            '+228',  # Togo
            '+229',  # Benin
            '+230',  # Mauritius
            '+231',  # Liberia
            '+232',  # Sierra Leone
            '+235',  # Chad
            '+236',  # Central African Republic
            '+238',  # Cape Verde
            '+239',  # Sao Tome and Principe
            '+240',  # Equatorial Guinea
            '+241',  # Gabon
            '+242',  # Republic of the Congo
            '+243',  # Democratic Republic of the Congo
            '+244',  # Angola
            '+245',  # Guinea-Bissau
            '+246',  # British Indian Ocean Territory
            '+248',  # Seychelles
            '+249',  # Sudan
            '+250',  # Rwanda
            '+251',  # Ethiopia
            '+252',  # Somalia
            '+253',  # Djibouti
            '+257',  # Burundi
            '+258',  # Mozambique
            '+260',  # Zambia
            '+261',  # Madagascar
            '+262',  # Reunion
            '+263',  # Zimbabwe
            '+264',  # Namibia
            '+265',  # Malawi
            '+266',  # Lesotho
            '+267',  # Botswana
            '+268',  # Swaziland
            '+269',  # Comoros
            '+290',  # Saint Helena
            '+291',  # Eritrea
            '+297',  # Aruba
            '+298',  # Faroe Islands
            '+299',  # Greenland
        ]
    
    def is_african_number(self, phone_number):
        """Check if phone number is from an African country"""
        phone_number = phone_number.strip()
        if not phone_number.startswith('+'):
            return False
        
        for code in self.african_country_codes:
            if phone_number.startswith(code):
                return True
        return False
    
    def format_phone_number(self, phone_number):
        """Format phone number to international format"""
        phone_number = phone_number.strip().replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        if not phone_number.startswith('+'):
            # Assume US number if no country code
            if len(phone_number) == 10:
                phone_number = '+1' + phone_number
            elif len(phone_number) == 11 and phone_number.startswith('1'):
                phone_number = '+' + phone_number
        
        return phone_number
    
    def send_sms_twilio(self, to_number, message):
        """Send SMS via Twilio"""
        try:
            if not self.twilio_client:
                return {
                    'success': False,
                    'error': 'Twilio not configured'
                }
            
            message_obj = self.twilio_client.messages.create(
                body=message,
                from_=self.twilio_phone_number,
                to=to_number
            )
            
            return {
                'success': True,
                'message_sid': message_obj.sid,
                'status': message_obj.status,
                'provider': 'twilio'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': 'twilio'
            }
    
    def send_sms_africastalking(self, to_number, message):
        """Send SMS via Africa's Talking"""
        try:
            if not self.africastalking_username or not self.africastalking_api_key:
                return {
                    'success': False,
                    'error': 'Africa\'s Talking not configured'
                }
            
            headers = {
                'apiKey': self.africastalking_api_key,
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json'
            }
            
            data = {
                'username': self.africastalking_username,
                'to': to_number,
                'message': message,
                'from': self.africastalking_sender_id
            }
            
            response = requests.post(
                f"{self.africastalking_base_url}/messaging",
                headers=headers,
                data=data
            )
            
            if response.status_code == 201:
                result = response.json()
                sms_message_data = result.get('SMSMessageData', {})
                recipients = sms_message_data.get('Recipients', [])
                
                if recipients and len(recipients) > 0:
                    recipient = recipients[0]
                    if recipient.get('status') == 'Success':
                        return {
                            'success': True,
                            'message_id': recipient.get('messageId'),
                            'status': recipient.get('status'),
                            'provider': 'africastalking'
                        }
                    else:
                        return {
                            'success': False,
                            'error': recipient.get('status'),
                            'provider': 'africastalking'
                        }
                else:
                    return {
                        'success': False,
                        'error': 'No recipients in response',
                        'provider': 'africastalking'
                    }
            else:
                return {
                    'success': False,
                    'error': f'HTTP {response.status_code}: {response.text}',
                    'provider': 'africastalking'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': 'africastalking'
            }
    
    def send_sms(self, to_number, message, preferred_provider=None):
        """Send SMS with automatic provider selection and fallback"""
        to_number = self.format_phone_number(to_number)
        
        # Determine provider order
        if preferred_provider == 'africastalking':
            providers = ['africastalking', 'twilio']
        elif preferred_provider == 'twilio':
            providers = ['twilio', 'africastalking']
        else:
            # Auto-select based on number
            if self.is_african_number(to_number):
                providers = ['africastalking', 'twilio']
            else:
                providers = ['twilio', 'africastalking']
        
        last_error = None
        
        for provider in providers:
            if provider == 'twilio':
                result = self.send_sms_twilio(to_number, message)
            elif provider == 'africastalking':
                result = self.send_sms_africastalking(to_number, message)
            else:
                continue
            
            if result['success']:
                return result
            else:
                last_error = result
        
        # If all providers failed
        return {
            'success': False,
            'error': f'All providers failed. Last error: {last_error.get("error") if last_error else "Unknown"}',
            'provider': 'none'
        }
    
    def send_booking_confirmation(self, phone_number, booking_data):
        """Send booking confirmation SMS"""
        booking_type = booking_data.get('booking_type', 'travel')
        booking_id = booking_data.get('booking_id', 'N/A')
        amount = booking_data.get('amount', 0)
        currency = booking_data.get('currency', 'USD')
        
        if booking_type == 'flight':
            origin = booking_data.get('origin', 'N/A')
            destination = booking_data.get('destination', 'N/A')
            departure_date = booking_data.get('departure_date', 'N/A')
            
            message = f"""
Anuju Travel - Booking Confirmed!

Flight Booking #{booking_id}
Route: {origin} → {destination}
Date: {departure_date}
Amount: {currency} {amount}

Check your email for details.
Safe travels!
            """.strip()
        
        elif booking_type == 'hotel':
            hotel_name = booking_data.get('hotel_name', 'N/A')
            check_in = booking_data.get('check_in_date', 'N/A')
            check_out = booking_data.get('check_out_date', 'N/A')
            
            message = f"""
Anuju Travel - Booking Confirmed!

Hotel Booking #{booking_id}
Hotel: {hotel_name}
Check-in: {check_in}
Check-out: {check_out}
Amount: {currency} {amount}

Check your email for details.
Enjoy your stay!
            """.strip()
        
        else:
            message = f"""
Anuju Travel - Booking Confirmed!

Booking #{booking_id}
Amount: {currency} {amount}

Thank you for choosing Anuju Travel!
Check your email for details.
            """.strip()
        
        return self.send_sms(phone_number, message)
    
    def send_payment_confirmation(self, phone_number, payment_data):
        """Send payment confirmation SMS"""
        booking_id = payment_data.get('booking_id', 'N/A')
        amount = payment_data.get('amount', 0)
        currency = payment_data.get('currency', 'USD')
        payment_method = payment_data.get('payment_method', 'card')
        
        message = f"""
Anuju Travel - Payment Received!

Booking #{booking_id}
Amount: {currency} {amount}
Method: {payment_method.title()}

Your booking is confirmed.
Thank you for your payment!
        """.strip()
        
        return self.send_sms(phone_number, message)
    
    def send_booking_reminder(self, phone_number, booking_data):
        """Send booking reminder SMS"""
        booking_type = booking_data.get('booking_type', 'travel')
        booking_id = booking_data.get('booking_id', 'N/A')
        
        if booking_type == 'flight':
            departure_date = booking_data.get('departure_date', 'N/A')
            departure_time = booking_data.get('departure_time', 'N/A')
            origin = booking_data.get('origin', 'N/A')
            
            message = f"""
Anuju Travel - Flight Reminder

Booking #{booking_id}
Departure: {departure_date} at {departure_time}
From: {origin}

Please arrive 2 hours early for international flights.
Have a great trip!
            """.strip()
        
        elif booking_type == 'hotel':
            check_in_date = booking_data.get('check_in_date', 'N/A')
            hotel_name = booking_data.get('hotel_name', 'N/A')
            
            message = f"""
Anuju Travel - Hotel Reminder

Booking #{booking_id}
Check-in: {check_in_date}
Hotel: {hotel_name}

Looking forward to your stay!
            """.strip()
        
        return self.send_sms(phone_number, message)
    
    def send_cancellation_notice(self, phone_number, booking_data):
        """Send booking cancellation SMS"""
        booking_id = booking_data.get('booking_id', 'N/A')
        refund_amount = booking_data.get('refund_amount', 0)
        currency = booking_data.get('currency', 'USD')
        
        message = f"""
Anuju Travel - Booking Cancelled

Booking #{booking_id} has been cancelled.

Refund: {currency} {refund_amount}
Processing time: 3-5 business days

Contact support if you need assistance.
        """.strip()
        
        return self.send_sms(phone_number, message)
    
    def get_provider_status(self):
        """Get status of SMS providers"""
        status = {
            'twilio': {
                'configured': bool(self.twilio_client),
                'account_sid': self.twilio_account_sid[:8] + '...' if self.twilio_account_sid else None,
                'phone_number': self.twilio_phone_number
            },
            'africastalking': {
                'configured': bool(self.africastalking_username and self.africastalking_api_key),
                'username': self.africastalking_username,
                'sender_id': self.africastalking_sender_id
            }
        }
        
        return status

