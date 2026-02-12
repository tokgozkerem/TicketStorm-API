from rest_framework import viewsets, permissions
from django.db.models import Count, Q
from .models import Event, Seat
from .serializers import EventSerializer, EventDetailSerializer

class EventViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows events to be viewed.
    """
    queryset = Event.objects.annotate(
        available_seats_count=Count('seats', filter=Q(seats__status=Seat.Status.AVAILABLE))
    ).order_by('date')
    
    permission_classes = [permissions.AllowAny]

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return EventDetailSerializer
        return EventSerializer
