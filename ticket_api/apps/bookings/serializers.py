from rest_framework import serializers
from .models import Booking, Ticket
from .services import BookingService

class TicketSerializer(serializers.ModelSerializer):
    seat_id = serializers.IntegerField(source='seat.id')
    row = serializers.CharField(source='seat.row')
    number = serializers.IntegerField(source='seat.number')

    class Meta:
        model = Ticket
        fields = ['id', 'seat_id', 'row', 'number', 'price_at_purchase']

class BookingSerializer(serializers.ModelSerializer):
    tickets = TicketSerializer(many=True, read_only=True)

    class Meta:
        model = Booking
        fields = ['id', 'event', 'status', 'total_price', 'created_at', 'expires_at', 'tickets']

class BookingCreateSerializer(serializers.Serializer):
    event_id = serializers.IntegerField()
    seat_ids = serializers.ListField(child=serializers.IntegerField(), min_length=1)
    idempotency_key = serializers.CharField(required=False, allow_blank=True)

    def create(self, validated_data):
        user = self.context['request'].user
        event_id = validated_data['event_id']
        seat_ids = validated_data['seat_ids']
        idempotency_key = validated_data.get('idempotency_key')
        
        # We'll need to fetch the event instance
        from ticket_api.apps.events.models import Event
        try:
            event = Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            raise serializers.ValidationError("Event not found")

        return BookingService.create_booking(user, event, seat_ids, idempotency_key)
