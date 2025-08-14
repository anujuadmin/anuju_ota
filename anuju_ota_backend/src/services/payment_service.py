"""
Payment service for handling multiple payment gateways
Supports Stripe, PayPal, and Flutterwave for international and African markets
"""

import os
import stripe
import paypalrestsdk
import requests
from datetime import datetime
import uuid
import json

class PaymentService:
    """Unified payment service for multiple gateways"""
    
    def __init__(self):
        # Initialize Stripe
        stripe.api_key = os.getenv('STRIPE_SECRET_KEY')
        self.stripe_publishable_key = os.getenv('STRIPE_PUBLISHABLE_KEY')
        
        # Initialize PayPal
        paypalrestsdk.configure({
            "mode": os.getenv('PAYPAL_MODE', 'sandbox'),  # sandbox or live
            "client_id": os.getenv('PAYPAL_CLIENT_ID'),
            "client_secret": os.getenv('PAYPAL_CLIENT_SECRET')
        })
        
        # Flutterwave configuration
        self.flutterwave_secret_key = os.getenv('FLUTTERWAVE_SECRET_KEY')
        self.flutterwave_public_key = os.getenv('FLUTTERWAVE_PUBLIC_KEY')
        self.flutterwave_base_url = "https://api.flutterwave.com/v3"
    
    def create_stripe_payment_intent(self, amount, currency='usd', metadata=None):
        """Create a Stripe payment intent"""
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),  # Stripe expects amount in cents
                currency=currency.lower(),
                metadata=metadata or {},
                automatic_payment_methods={
                    'enabled': True,
                },
            )
            
            return {
                'success': True,
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id,
                'amount': amount,
                'currency': currency
            }
        except stripe.error.StripeError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def confirm_stripe_payment(self, payment_intent_id):
        """Confirm a Stripe payment"""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                'success': True,
                'status': intent.status,
                'amount_received': intent.amount_received / 100,
                'currency': intent.currency
            }
        except stripe.error.StripeError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_paypal_payment(self, amount, currency='USD', return_url=None, cancel_url=None, description="Travel booking payment"):
        """Create a PayPal payment"""
        try:
            payment = paypalrestsdk.Payment({
                "intent": "sale",
                "payer": {
                    "payment_method": "paypal"
                },
                "redirect_urls": {
                    "return_url": return_url or "http://localhost:3000/payment/success",
                    "cancel_url": cancel_url or "http://localhost:3000/payment/cancel"
                },
                "transactions": [{
                    "item_list": {
                        "items": [{
                            "name": description,
                            "sku": "travel_booking",
                            "price": str(amount),
                            "currency": currency,
                            "quantity": 1
                        }]
                    },
                    "amount": {
                        "total": str(amount),
                        "currency": currency
                    },
                    "description": description
                }]
            })
            
            if payment.create():
                # Find approval URL
                approval_url = None
                for link in payment.links:
                    if link.rel == "approval_url":
                        approval_url = link.href
                        break
                
                return {
                    'success': True,
                    'payment_id': payment.id,
                    'approval_url': approval_url,
                    'amount': amount,
                    'currency': currency
                }
            else:
                return {
                    'success': False,
                    'error': payment.error
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def execute_paypal_payment(self, payment_id, payer_id):
        """Execute a PayPal payment after approval"""
        try:
            payment = paypalrestsdk.Payment.find(payment_id)
            
            if payment.execute({"payer_id": payer_id}):
                return {
                    'success': True,
                    'payment_id': payment_id,
                    'state': payment.state,
                    'transactions': payment.transactions
                }
            else:
                return {
                    'success': False,
                    'error': payment.error
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_flutterwave_payment(self, amount, currency, email, phone_number, name, redirect_url=None):
        """Create a Flutterwave payment"""
        try:
            headers = {
                'Authorization': f'Bearer {self.flutterwave_secret_key}',
                'Content-Type': 'application/json'
            }
            
            tx_ref = f"anuju_tx_{uuid.uuid4().hex[:12]}"
            
            payload = {
                "tx_ref": tx_ref,
                "amount": str(amount),
                "currency": currency,
                "redirect_url": redirect_url or "http://localhost:3000/payment/flutterwave/callback",
                "payment_options": "card,mobilemoney,ussd,banktransfer",
                "customer": {
                    "email": email,
                    "phonenumber": phone_number,
                    "name": name
                },
                "customizations": {
                    "title": "Anuju Travel Booking",
                    "description": "Payment for travel booking",
                    "logo": "https://anuju.com/logo.png"
                }
            }
            
            response = requests.post(
                f"{self.flutterwave_base_url}/payments",
                headers=headers,
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    return {
                        'success': True,
                        'payment_link': data['data']['link'],
                        'tx_ref': tx_ref,
                        'amount': amount,
                        'currency': currency
                    }
            
            return {
                'success': False,
                'error': response.json() if response.status_code != 200 else 'Unknown error'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_flutterwave_payment(self, transaction_id):
        """Verify a Flutterwave payment"""
        try:
            headers = {
                'Authorization': f'Bearer {self.flutterwave_secret_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.flutterwave_base_url}/transactions/{transaction_id}/verify",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    transaction_data = data['data']
                    return {
                        'success': True,
                        'status': transaction_data['status'],
                        'amount': float(transaction_data['amount']),
                        'currency': transaction_data['currency'],
                        'tx_ref': transaction_data['tx_ref'],
                        'flw_ref': transaction_data['flw_ref']
                    }
            
            return {
                'success': False,
                'error': response.json() if response.status_code != 200 else 'Verification failed'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_supported_currencies(self):
        """Get list of supported currencies for each payment gateway"""
        return {
            'stripe': [
                'USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY', 'CHF', 'SEK', 'NOK', 'DKK',
                'PLN', 'CZK', 'HUF', 'BGN', 'RON', 'HRK', 'ISK', 'MXN', 'BRL', 'SGD',
                'HKD', 'NZD', 'MYR', 'THB', 'INR', 'KRW', 'TWD', 'PHP'
            ],
            'paypal': [
                'USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY', 'CHF', 'SEK', 'NOK', 'DKK',
                'PLN', 'CZK', 'HUF', 'ILS', 'MXN', 'BRL', 'TWD', 'THB', 'SGD', 'HKD',
                'NZD', 'PHP', 'MYR', 'RUB'
            ],
            'flutterwave': [
                'NGN', 'USD', 'EUR', 'GBP', 'KES', 'UGX', 'TZS', 'ZAR', 'XAF', 'XOF',
                'GHS', 'SLL', 'LRD', 'MWK', 'ZMW', 'RWF', 'ETB', 'EGP', 'MAD', 'DZD'
            ]
        }
    
    def get_recommended_gateway(self, currency, country_code=None):
        """Get recommended payment gateway based on currency and country"""
        currency = currency.upper()
        
        # African currencies - prefer Flutterwave
        african_currencies = ['NGN', 'KES', 'UGX', 'TZS', 'ZAR', 'XAF', 'XOF', 'GHS', 'SLL', 'LRD', 'MWK', 'ZMW', 'RWF', 'ETB', 'EGP', 'MAD', 'DZD']
        if currency in african_currencies:
            return 'flutterwave'
        
        # Major international currencies - prefer Stripe for better rates
        if currency in ['USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY']:
            return 'stripe'
        
        # Other currencies - check availability
        supported = self.get_supported_currencies()
        
        if currency in supported['stripe']:
            return 'stripe'
        elif currency in supported['paypal']:
            return 'paypal'
        elif currency in supported['flutterwave']:
            return 'flutterwave'
        
        # Default to USD with Stripe
        return 'stripe'
    
    def calculate_fees(self, amount, currency, gateway):
        """Calculate estimated fees for each payment gateway"""
        fees = {
            'stripe': {
                'percentage': 2.9,
                'fixed': 0.30 if currency == 'USD' else 0.25,
                'currency': 'USD' if currency == 'USD' else 'EUR'
            },
            'paypal': {
                'percentage': 3.49,
                'fixed': 0.49 if currency == 'USD' else 0.35,
                'currency': currency
            },
            'flutterwave': {
                'percentage': 1.4,
                'fixed': 0,
                'currency': currency
            }
        }
        
        if gateway in fees:
            fee_info = fees[gateway]
            percentage_fee = amount * (fee_info['percentage'] / 100)
            total_fee = percentage_fee + fee_info['fixed']
            
            return {
                'gateway': gateway,
                'amount': amount,
                'fee': round(total_fee, 2),
                'net_amount': round(amount - total_fee, 2),
                'currency': currency
            }
        
        return None

