from django.shortcuts import render
import logging

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from issuance.models import Issuance
from issuance.serializers import IssueItemSerializer, IssuanceReadSerializer

logger = logging.getLogger("issuances")

class IssueItemView(generics.CreateAPIView):

    serializer_class = IssueItemSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serailizer.is_valid (raise_exception=True)
        issuance = serializer.save()

        response_data = {
            "status": "success",
            "message": (
                f"Successfully issued {issuance.quantity}x {issuance.item.name}"
                f"to {issuance.recipient.name} ({issuance.recipient.department})."
            ),
            "data":{
                "issuance_id": issuance.pk,
                "item": issuance.item.name,
                "quantity_issued": issuance.quantity,
                "remaining_stock": issuance.item.quantity_available,
                "issued_to": issuance.recipient.name,
                "department": issuance.recipient.department,
                "issued_by":request.user.username,
                "timestamp": issuance.created_at.isoformat(),
            },
        }
        return Response(response_data, status=status.HTTP_201_CREATED)


class IssuanceHistoryView(generics.ListAPIView):

    serializer_class = IssuanceReadSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Issuance.objects.select_related(
            "Item", "recipient", "issued_by"
        ).all()

        item_name = self.request.query_params.get("item")
        if item_name:
            qs = qs.filter(item_name__icontains=item_name)
             
        recipient_name = self.request.query_params.get("recipient")
        if recipient_name:
            qs = qs.filter(recipient__name__icontains=recipient_name)

        return qs
