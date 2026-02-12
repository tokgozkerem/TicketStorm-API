from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from rest_framework.exceptions import ValidationError
from ticket_api.apps.events.models import Seat
from ticket_api.apps.bookings.models import Booking, Ticket

class BookingService:
    @staticmethod
    def create_booking(user, event, seat_ids, idempotency_key=None):
        """
        Creates a booking for a list of seats.
        Uses select_for_update to prevent race conditions.
        """
        # 1. Start an atomic transaction
        with transaction.atomic():
            # 2. Lock the seats for the specific event
            # select_for_update() blocks other transactions from modifying these rows
            seats = Seat.objects.select_for_update().filter(
                id__in=seat_ids, 
                event=event,
                status=Seat.Status.AVAILABLE
            )
            
            # 3. Verify that all requested seats were found and available
            if len(seats) != len(seat_ids):
                raise ValidationError("One or more seats are no longer available or do not exist.")
            
            total_price = sum(seat.price for seat in seats)
            expires_at = timezone.now() + timedelta(minutes=15)
            
            # 4. Create the booking
            booking = Booking.objects.create(
                user=user,
                event=event,
                total_price=total_price,
                expires_at=expires_at,
                idempotency_key=idempotency_key
            )
            
            # 5. Create tickets and update seat status
            for seat in seats:
                Ticket.objects.create(
                    booking=booking,
                    seat=seat,
                    price_at_purchase=seat.price
                )
                seat.status = Seat.Status.RESERVED
                seat.save()
            
            return booking

    @staticmethod
    def confirm_payment(booking_id):
        """
        Confirms the booking after a successful payment simulation.
        """
        with transaction.atomic():
            booking = Booking.objects.select_for_update().get(id=booking_id)
            
            if booking.status != Booking.Status.PENDING:
                raise ValidationError(f"Booking cannot be confirmed from status: {booking.status}")
                
            booking.status = Booking.Status.CONFIRMED
            booking.save()
            
            # Mark seats as SOLD
            seats = [ticket.seat for ticket in booking.tickets.all()]
            for seat in seats:
                seat.status = Seat.Status.SOLD
                seat.save()
            
            return booking
