from django.core.management.base import BaseCommand
from ticket_api.apps.events.models import Event, Seat
from django.utils import timezone
from datetime import timedelta
import random

class Command(BaseCommand):
    help = 'Seeds the database with events and seats'

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding events...")
        
        event1 = Event.objects.create(
            title="Rock Concert 2026",
            description="A huge rock concert in Warsaw.",
            date=timezone.now() + timedelta(days=30),
            location="PGE Narodowy"
        )
        
        event2 = Event.objects.create(
            title="Python Tech Summit",
            description="The biggest Python conference in Poland.",
            date=timezone.now() + timedelta(days=45),
            location="Warsaw Spire"
        )
        
        events = [event1, event2]
        
        for event in events:
            self.stdout.write(f"Creating seats for {event.title}...")
            seats = []
            for row in ['A', 'B', 'C', 'D', 'E']:
                for num in range(1, 11):
                    seats.append(Seat(
                        event=event,
                        row=row,
                        number=num,
                        price=random.choice([50, 75, 100, 150])
                    ))
            Seat.objects.bulk_create(seats)
            
        self.stdout.write(self.style.SUCCESS("Successfully seeded data!"))
