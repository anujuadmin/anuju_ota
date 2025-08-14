from flask import Blueprint, request, jsonify
from src.services.payment_service import PaymentService
from src.models.user import db
from src.models.booking import Booking, Payment
from datetime import datetime
import uuid

payments_bp = Blueprint('payments', __name__)
payment_service = PaymentService()

@payments_bp.route('/gateways', methods=['GET'])
def get_payment_gateways():
    """Get available payment gateways and supported currencies"""
    try:
        supported_currencies = payment_service.get_supported_currencies()
        
        return jsonify({
            'gateways': {
                'stripe': {
                    'name': 'Stripe',
                    'description': 'International card payments',
                    'supported_currencies': supported_currencies['stripe'],
                    'logo': '/assets/stripe-logo.png'
                },
                'paypal': {
                    'name': 'PayPal',
                    'description': 'PayPal payments worldwide',
                    'supported_currencies': supported_currencies['paypal'],
                    'logo': '/assets/paypal-logo.png'
                },
                'flutterwave': {
                    'name': 'Flutterwave',
                    'description': 'African payment solutions',
                    'supported_currencies': supported_currencies['flutterwave'],
                    'logo': '/assets/flutterwave-logo.png'
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/recommend', methods=['POST'])
def recommend_payment_gateway():
    """Recommend the best payment gateway for a given currency/country"""
    try:
        data = request.get_json()
        currency = data.get('currency', 'USD')
        country_code = data.get('country_code')
        amount = data.get('amount', 0)
        
        recommended_gateway = payment_service.get_recommended_gateway(currency, country_code)
        
        # Calculate fees for all available gateways
        fee_comparison = {}
        for gateway in ['stripe', 'paypal', 'flutterwave']:
            fees = payment_service.calculate_fees(amount, currency, gateway)
            if fees:
                fee_comparison[gateway] = fees
        
        return jsonify({
            'recommended_gateway': recommended_gateway,
            'currency': currency,
            'amount': amount,
            'fee_comparison': fee_comparison
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/stripe/create-intent', methods=['POST'])
def create_stripe_payment_intent():
    """Create a Stripe payment intent"""
    try:
        data = request.get_json()
        
        required_fields = ['amount', 'currency', 'booking_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        amount = float(data['amount'])
        currency = data['currency']
        booking_id = data['booking_id']
        
        # Verify booking exists
        booking = Booking.query.get(booking_id)
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        # Create payment intent
        result = payment_service.create_stripe_payment_intent(
            amount=amount,
            currency=currency,
            metadata={
                'booking_id': booking_id,
                'user_id': booking.user_id
            }
        )
        
        if result['success']:
            # Create payment record
            payment = Payment(
                booking_id=booking_id,
                payment_method='stripe',
                amount=amount,
                currency=currency,
                payment_status='pending',
                gateway_payment_id=result['payment_intent_id']
            )
            db.session.add(payment)
            db.session.commit()
            
            return jsonify({
                'client_secret': result['client_secret'],
                'payment_id': payment.payment_id,
                'amount': amount,
                'currency': currency
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/stripe/confirm', methods=['POST'])
def confirm_stripe_payment():
    """Confirm a Stripe payment"""
    try:
        data = request.get_json()
        
        if 'payment_intent_id' not in data:
            return jsonify({'error': 'Missing payment_intent_id'}), 400
        
        payment_intent_id = data['payment_intent_id']
        
        # Find payment record
        payment = Payment.query.filter_by(gateway_payment_id=payment_intent_id).first()
        if not payment:
            return jsonify({'error': 'Payment record not found'}), 404
        
        # Confirm payment with Stripe
        result = payment_service.confirm_stripe_payment(payment_intent_id)
        
        if result['success']:
            # Update payment status
            if result['status'] == 'succeeded':
                payment.payment_status = 'completed'
                payment.processed_at = datetime.utcnow()
                
                # Update booking status
                booking = Booking.query.get(payment.booking_id)
                if booking:
                    booking.payment_status = 'completed'
                
                db.session.commit()
                
                return jsonify({
                    'status': 'success',
                    'payment_id': payment.payment_id,
                    'amount': result['amount_received'],
                    'currency': result['currency']
                }), 200
            else:
                payment.payment_status = 'failed'
                db.session.commit()
                
                return jsonify({
                    'status': 'failed',
                    'message': f'Payment status: {result["status"]}'
                }), 400
        else:
            return jsonify({'error': result['error']}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/paypal/create', methods=['POST'])
def create_paypal_payment():
    """Create a PayPal payment"""
    try:
        data = request.get_json()
        
        required_fields = ['amount', 'currency', 'booking_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        amount = float(data['amount'])
        currency = data['currency']
        booking_id = data['booking_id']
        
        # Verify booking exists
        booking = Booking.query.get(booking_id)
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        # Create PayPal payment
        result = payment_service.create_paypal_payment(
            amount=amount,
            currency=currency,
            return_url=data.get('return_url'),
            cancel_url=data.get('cancel_url'),
            description=f"Travel booking #{booking_id}"
        )
        
        if result['success']:
            # Create payment record
            payment = Payment(
                booking_id=booking_id,
                payment_method='paypal',
                amount=amount,
                currency=currency,
                payment_status='pending',
                gateway_payment_id=result['payment_id']
            )
            db.session.add(payment)
            db.session.commit()
            
            return jsonify({
                'approval_url': result['approval_url'],
                'payment_id': payment.payment_id,
                'paypal_payment_id': result['payment_id'],
                'amount': amount,
                'currency': currency
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/paypal/execute', methods=['POST'])
def execute_paypal_payment():
    """Execute a PayPal payment after approval"""
    try:
        data = request.get_json()
        
        required_fields = ['payment_id', 'payer_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        paypal_payment_id = data['payment_id']
        payer_id = data['payer_id']
        
        # Find payment record
        payment = Payment.query.filter_by(gateway_payment_id=paypal_payment_id).first()
        if not payment:
            return jsonify({'error': 'Payment record not found'}), 404
        
        # Execute PayPal payment
        result = payment_service.execute_paypal_payment(paypal_payment_id, payer_id)
        
        if result['success']:
            # Update payment status
            payment.payment_status = 'completed'
            payment.processed_at = datetime.utcnow()
            
            # Update booking status
            booking = Booking.query.get(payment.booking_id)
            if booking:
                booking.payment_status = 'completed'
            
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'payment_id': payment.payment_id,
                'paypal_payment_id': paypal_payment_id,
                'state': result['state']
            }), 200
        else:
            payment.payment_status = 'failed'
            db.session.commit()
            
            return jsonify({'error': result['error']}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/flutterwave/create', methods=['POST'])
def create_flutterwave_payment():
    """Create a Flutterwave payment"""
    try:
        data = request.get_json()
        
        required_fields = ['amount', 'currency', 'booking_id', 'customer']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        amount = float(data['amount'])
        currency = data['currency']
        booking_id = data['booking_id']
        customer = data['customer']
        
        # Verify booking exists
        booking = Booking.query.get(booking_id)
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        # Create Flutterwave payment
        result = payment_service.create_flutterwave_payment(
            amount=amount,
            currency=currency,
            email=customer['email'],
            phone_number=customer.get('phone', ''),
            name=customer['name'],
            redirect_url=data.get('redirect_url')
        )
        
        if result['success']:
            # Create payment record
            payment = Payment(
                booking_id=booking_id,
                payment_method='flutterwave',
                amount=amount,
                currency=currency,
                payment_status='pending',
                gateway_payment_id=result['tx_ref']
            )
            db.session.add(payment)
            db.session.commit()
            
            return jsonify({
                'payment_link': result['payment_link'],
                'payment_id': payment.payment_id,
                'tx_ref': result['tx_ref'],
                'amount': amount,
                'currency': currency
            }), 200
        else:
            return jsonify({'error': result['error']}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/flutterwave/verify', methods=['POST'])
def verify_flutterwave_payment():
    """Verify a Flutterwave payment"""
    try:
        data = request.get_json()
        
        if 'transaction_id' not in data:
            return jsonify({'error': 'Missing transaction_id'}), 400
        
        transaction_id = data['transaction_id']
        
        # Verify payment with Flutterwave
        result = payment_service.verify_flutterwave_payment(transaction_id)
        
        if result['success']:
            # Find payment record by tx_ref
            payment = Payment.query.filter_by(gateway_payment_id=result['tx_ref']).first()
            if not payment:
                return jsonify({'error': 'Payment record not found'}), 404
            
            if result['status'] == 'successful':
                # Update payment status
                payment.payment_status = 'completed'
                payment.processed_at = datetime.utcnow()
                
                # Update booking status
                booking = Booking.query.get(payment.booking_id)
                if booking:
                    booking.payment_status = 'completed'
                
                db.session.commit()
                
                return jsonify({
                    'status': 'success',
                    'payment_id': payment.payment_id,
                    'amount': result['amount'],
                    'currency': result['currency'],
                    'flw_ref': result['flw_ref']
                }), 200
            else:
                payment.payment_status = 'failed'
                db.session.commit()
                
                return jsonify({
                    'status': 'failed',
                    'message': f'Payment status: {result["status"]}'
                }), 400
        else:
            return jsonify({'error': result['error']}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/status/<payment_id>', methods=['GET'])
def get_payment_status(payment_id):
    """Get payment status"""
    try:
        payment = Payment.query.get(payment_id)
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        return jsonify({
            'payment_id': payment.payment_id,
            'booking_id': payment.booking_id,
            'payment_method': payment.payment_method,
            'amount': float(payment.amount),
            'currency': payment.currency,
            'status': payment.payment_status,
            'created_at': payment.created_at.isoformat(),
            'processed_at': payment.processed_at.isoformat() if payment.processed_at else None
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/refund', methods=['POST'])
def process_refund():
    """Process a payment refund"""
    try:
        data = request.get_json()
        
        required_fields = ['payment_id', 'reason']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        payment_id = data['payment_id']
        reason = data['reason']
        amount = data.get('amount')  # Partial refund amount (optional)
        
        payment = Payment.query.get(payment_id)
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        if payment.payment_status != 'completed':
            return jsonify({'error': 'Can only refund completed payments'}), 400
        
        # TODO: Implement actual refund logic for each gateway
        # For now, just update the status
        payment.payment_status = 'refunded'
        payment.refund_reason = reason
        payment.refunded_at = datetime.utcnow()
        
        # Update booking status
        booking = Booking.query.get(payment.booking_id)
        if booking:
            booking.payment_status = 'refunded'
            booking.booking_status = 'cancelled'
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'payment_id': payment_id,
            'refund_amount': float(amount) if amount else float(payment.amount),
            'message': 'Refund processed successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

