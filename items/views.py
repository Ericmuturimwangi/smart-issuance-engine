import logging
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from items.models import Item, Recipient
from items.serializers import (
    ItemSerializer,
    ItemListSerializer,
    RecipientSerializer,
    RecipientListSerializer,
)

logger = logging.getLogger("items")


class ItemListCreateView(generics.ListCreateAPIView):

    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return ItemListSerializer
        return ItemSerializer

    def get_queryset(self):
        qs = Item.objects.all()

        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(name__icontains=search.strip())

        in_stock = self.request.query_params.get("in_stock")
        if in_stock and in_stock.lower() in ("true", "1", "yes"):
            qs = qs.filter(quantity_available__gt=0)

        return qs

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save()

        logger.info(
            "Item created: '%s' (stock: %d) by user %s",
            item.name,
            item.quantity_available,
            request.user.username,
        )

        return Response(
            {
                "status": "success",
                "message": f"Item '{item.name}' created successfully.",
                "data": ItemSerializer(item).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ItemDetailView(generics.RetrieveUpdateDestroyAPIView):

    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        item = serializer.save()

        logger.info(
            "Item updated: '%s' (stock: %d) by user %s",
            item.name,
            item.quantity_available,
            request.user.username,
        )

        return Response(
            {
                "status": "success",
                "message": f"Item '{item.name}' updated successfully.",
                "data": ItemSerializer(item).data,
            },
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()

        if instance.issuances.exists():
            return Response(
                {
                    "status": "error",
                    "message": (
                        f"Cannot delete '{instance.name}': it has "
                        f"{instance.issuances.count()} issuance record(s). "
                        "Set stock to 0 instead."
                    ),
                    "errors": {},
                },
                status=status.HTTP_409_CONFLICT,
            )

        name = instance.name
        instance.delete()

        logger.info(
            "Item deleted: '%s' by user %s",
            name,
            request.user.username,
        )

        return Response(
            {
                "status": "success",
                "message": f"Item '{name}' deleted successfully.",
                "data": {},
            },
            status=status.HTTP_200_OK,
        )


class RecipientListCreateView(generics.ListCreateAPIView):

    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return RecipientListSerializer
        return RecipientSerializer

    def get_queryset(self):
        qs = Recipient.objects.all()

        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(name__icontains=search.strip())

        department = self.request.query_params.get("department")
        if department:
            qs = qs.filter(department__iexact=department.strip())

        return qs

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        recipient = serializer.save()

        logger.info(
            "Recipient created: '%s' (%s) by user %s",
            recipient.name,
            recipient.department,
            request.user.username,
        )

        return Response(
            {
                "status": "success",
                "message": f"Recipient '{recipient.name}' created successfully.",
                "data": RecipientSerializer(recipient).data,
            },
            status=status.HTTP_201_CREATED,
        )


class RecipientDetailView(generics.RetrieveUpdateAPIView):

    queryset = Recipient.objects.all()
    serializer_class = RecipientSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        recipient = serializer.save()

        logger.info(
            "Recipient updated: '%s' (%s) by user %s",
            recipient.name,
            recipient.department,
            request.user.username,
        )

        return Response(
            {
                "status": "success",
                "message": f"Recipient '{recipient.name}' updated successfully.",
                "data": RecipientSerializer(recipient).data,
            },
        )