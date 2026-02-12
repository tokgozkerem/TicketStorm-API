import pytest
from django.contrib.auth import get_user_model
from ticket_api.apps.events.models import Event, Seat
from ticket_api.apps.bookings.services import BookingService
from django.utils import timezone
from concurrent.futures import ThreadPoolExecutor
import threading

User = get_user_model()

@pytest.mark.django_db(transaction=True)
def test_concurrency_seat_booking():
    # Setup
    event = Event.objects.create(
        title="Concurrent Event",
        date=timezone.now(),
        location="Test Location"
    )
    seat = Seat.objects.create(
        event=event,
        row="A",
        number=1,
        price=100
    )
    
    users = []
    for i in range(10):
        users.append(User.objects.create_user(
            username=f"user_{i}", 
            email=f"user_{i}@example.com",
            password="password"
        ))
    
    results = []
    barrier = threading.Barrier(10) # Synchronize threads to start at the same time

    def attempt_booking(user):
        barrier.wait() # Wait for all threads
        try:
            booking = BookingService.create_booking(user, event, [seat.id])
            return ("SUCCESS", user.username)
        except Exception as e:
            return ("FAILED", str(e))

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(attempt_booking, users))

    # Verification
    successes = [r for r in results if r[0] == "SUCCESS"]
    failures = [r for r in results if r[0] == "FAILED"]
    
    assert len(successes) == 1, f"Expected 1 success, got {len(successes)}"
    assert len(failures) == 9, f"Expected 9 failures, got {len(failures)}"
    
    # Check DB state
    seat.refresh_from_db()
    assert seat.status == Seat.Status.RESERVED
