from celery import shared_task
from django.db import transaction
from django.utils import timezone
from ticket_api.apps.bookings.models import Booking
from ticket_api.apps.events.models import Seat

@shared_task
def cleanup_expired_bookings():
    """
    Task to find PENDING bookings that have expired and release the seats.
    """
    now = timezone.now()
    expired_bookings = Booking.objects.filter(
        status=Booking.Status.PENDING,
        expires_at__lt=now
    )
    
    count = 0
    for booking in expired_bookings:
        with transaction.atomic():
            # Double check status inside transaction with lock
            b = Booking.objects.select_for_update().get(id=booking.id)
            if b.status == Booking.Status.PENDING:
                b.status = Booking.Status.EXPIRED
                b.save()
                
                # Release seats
                seats = [ticket.seat for ticket in b.tickets.all()]
                for seat in seats:
                    seat.status = Seat.Status.AVAILABLE
                    seat.save()
                count += 1
                
    return f"Cleaned up {count} expired bookings."

@shared_task
def send_ticket_email(booking_id):
    """
    Simulation of sending an email with the ticket PDF.
    In a real app, this would use a library like ReportLab or WeasyPrint.
    """
    # Simulate slow process
    import time
    time.sleep(5)
    return f"Ticket email sent for booking {booking_id}"
