from django.db import models

class Event(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    date = models.DateTimeField()
    location = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Seat(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Available'
        RESERVED = 'RESERVED', 'Reserved'
        SOLD = 'SOLD', 'Sold'

    event = models.ForeignKey(Event, related_name='seats', on_delete=models.CASCADE)
    row = models.CharField(max_length=10)
    number = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # This is crucial for data integrity
    version = models.IntegerField(default=0) # For optimistic locking (optional but good)

    class Meta:
        unique_together = ('event', 'row', 'number')

    def __str__(self):
        return f"{self.event.title} - {self.row}{self.number} ({self.status})"
