from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Booking
from .serializers import BookingSerializer, BookingCreateSerializer
from .services import BookingService
from .tasks import send_ticket_email

class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return BookingCreateSerializer
        return BookingSerializer

    def get_queryset(self):
        # Users can only see their own bookings
        return self.queryset.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def confirm_payment(self, request, pk=None):
        """
        Simulate a payment confirmation.
        """
        booking = self.get_object()
        try:
            confirmed_booking = BookingService.confirm_payment(booking.id)
            # Trigger background task for email
            send_ticket_email.delay(str(confirmed_booking.id))
            
            serializer = BookingSerializer(confirmed_booking)
            return Response(serializer.data)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
