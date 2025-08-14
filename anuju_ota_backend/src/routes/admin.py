from flask import Blueprint, request, jsonify
from src.services.auth_service import AuthService
from src.models.user import db, User
from src.models.booking import Booking, Payment

admin_bp = Blueprint("admin", __name__)
auth_service = AuthService()

@admin_bp.route("/users", methods=["GET"])
@auth_service.require_admin
def get_all_users():
    """Get all users (admin only)"""
    try:
        users = User.query.all()
        return jsonify([user.to_dict() for user in users]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/users/<user_id>", methods=["GET"])
@auth_service.require_admin
def get_user_by_id(user_id):
    """Get user by ID (admin only)"""
    try:
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            return jsonify({"error": "User not found"}), 404
        return jsonify(user.to_dict()), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/users/<user_id>", methods=["PUT"])
@auth_service.require_admin
def update_user(user_id):
    """Update user details (admin only)"""
    try:
        data = request.get_json()
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            return jsonify({"error": "User not found"}), 404

        if "first_name" in data: user.first_name = data["first_name"]
        if "last_name" in data: user.last_name = data["last_name"]
        if "email" in data: user.email = data["email"]
        if "phone" in data: user.phone = data["phone"]
        if "is_admin" in data: user.is_admin = data["is_admin"]
        if "is_verified" in data: user.is_verified = data["is_verified"]
        if "role" in data: user.role = data["role"]

        db.session.commit()
        return jsonify({"message": "User updated successfully", "user": user.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/users/<user_id>", methods=["DELETE"])
@auth_service.require_admin
def delete_user(user_id):
    """Delete a user (admin only)"""
    try:
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            return jsonify({"error": "User not found"}), 404

        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "User deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/bookings", methods=["GET"])
@auth_service.require_admin
def get_all_bookings():
    """Get all bookings (admin only)"""
    try:
        bookings = Booking.query.all()
        return jsonify([booking.to_dict() for booking in bookings]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/bookings/<booking_id>", methods=["GET"])
@auth_service.require_admin
def get_booking_by_id(booking_id):
    """Get booking by ID (admin only)"""
    try:
        booking = Booking.query.filter_by(booking_id=booking_id).first()
        if not booking:
            return jsonify({"error": "Booking not found"}), 404
        return jsonify(booking.to_dict()), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/bookings/<booking_id>", methods=["PUT"])
@auth_service.require_admin
def update_booking(booking_id):
    """Update booking details (admin only)"""
    try:
        data = request.get_json()
        booking = Booking.query.filter_by(booking_id=booking_id).first()
        if not booking:
            return jsonify({"error": "Booking not found"}), 404

        if "booking_status" in data: booking.booking_status = data["booking_status"]
        if "payment_status" in data: booking.payment_status = data["payment_status"]
        if "amount" in data: booking.amount = data["amount"]
        if "currency" in data: booking.currency = data["currency"]

        db.session.commit()
        return jsonify({"message": "Booking updated successfully", "booking": booking.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/payments", methods=["GET"])
@auth_service.require_admin
def get_all_payments():
    """Get all payments (admin only)"""
    try:
        payments = Payment.query.all()
        return jsonify([payment.to_dict() for payment in payments]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/payments/<payment_id>", methods=["GET"])
@auth_service.require_admin
def get_payment_by_id(payment_id):
    """Get payment by ID (admin only)"""
    try:
        payment = Payment.query.filter_by(payment_id=payment_id).first()
        if not payment:
            return jsonify({"error": "Payment not found"}), 404
        return jsonify(payment.to_dict()), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/payments/<payment_id>", methods=["PUT"])
@auth_service.require_admin
def update_payment(payment_id):
    """Update payment details (admin only)"""
    try:
        data = request.get_json()
        payment = Payment.query.filter_by(payment_id=payment_id).first()
        if not payment:
            return jsonify({"error": "Payment not found"}), 404

        if "payment_status" in data: payment.payment_status = data["payment_status"]
        if "amount" in data: payment.amount = data["amount"]
        if "currency" in data: payment.currency = data["currency"]

        db.session.commit()
        return jsonify({"message": "Payment updated successfully", "payment": payment.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@admin_bp.route("/payments/<payment_id>/refund", methods=["POST"])
@auth_service.require_admin
def admin_process_refund(payment_id):
    """Admin initiated refund (admin only)"""
    try:
        data = request.get_json()
        reason = data.get("reason", "Admin initiated refund")
        amount = data.get("amount")

        payment = Payment.query.filter_by(payment_id=payment_id).first()
        if not payment:
            return jsonify({"error": "Payment not found"}), 404

        if payment.payment_status != "completed":
            return jsonify({"error": "Can only refund completed payments"}), 400

        # TODO: Integrate with actual payment gateway refund API
        # For now, simulate refund
        payment.payment_status = "refunded"
        payment.refund_reason = reason
        payment.refunded_at = datetime.utcnow()

        booking = Booking.query.get(payment.booking_id)
        if booking:
            booking.payment_status = "refunded"
            booking.booking_status = "cancelled"

        db.session.commit()

        return jsonify({
            "message": "Refund processed successfully",
            "payment_id": payment_id,
            "refund_amount": float(amount) if amount else float(payment.amount),
            "status": "refunded"
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


