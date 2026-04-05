import re
import logging

from rest_framework import serializers
from django.db import transaction
from django.db.models import F

from items.models import Item, Recipient
from issuance.models import Issuance

logger = logging.getLogger('issuances')

MAX_ISSUANCE_QUANTITY = 1000
NAME_PATTERN = re.compile(r"^[a-zA-Z\s\-'.]+$")


class IssueItemSerializer(serializers.Serializer):

    item_name = serializers.CharField(max_length = 255, help_text="Name of the item to issue")
    quantity = serializers.IntegerField(min_value = 1, max_value= MAX_ISSUANCE_QUANTITY, help_text="Number of units to issue (1-1000)")
    issued_to = serializers.CharField(max_length=255, help_text = "Full name of the recipient")
    department = serializers.CharField(max_length = 255, help_text="Department of the recipient")
    notes = serializers.CharField(
        max_length = 2000, required=False, default="", help_text="Optional note"
    )

    def validate_item_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Item name must not be blank")
        return value


    def validate_issued_to(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Recipient name must not be blank")
        if not NAME_PATTERN.match(value):
            raise serializers.ValidationError(
            
                 "Recipient nmae contains invalid characters. "
                 "Only letters, spaces, hyphens, apostrohes, and periods are allowed"

            )
        return value

    def validate_department(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Department must not be blank.")
        return value


    def validate(self, attrs):

        item_name = attrs["item_name"]
 
        try:
            item = Item.objects.get(name__iexact=item_name)
        except Item.DoesNotExist:
            raise serializers.ValidationError(
                {"item_name": f"Item '{item_name}' does not exist in inventory."}
            )
        except Item.MultipleObjectsReturned:
            logger.error("Multiple items found for name '%s'", item_name)
            raise serializers.ValidationError(
                {"item_name": "Ambiguous item name. Contact an administrator."}
            )
 
        quantity = attrs["quantity"]
        if item.quantity_available < quantity:
            raise serializers.ValidationError(
                {
                    "quantity": (
                        f"Insufficient stock for '{item.name}'. "
                        f"Requested: {quantity}, available: {item.quantity_available}."
                    )
                }
            )

        attrs["_item"] = item
        return attrs

    def create(self, validated_data):

        item: Item = validated_data["_item"]
        quantity: int = validated_data["quantity"]
        issued_to: str = validated_data["issued_to"]
        department: str = validated_data["department"]
        notes: str = validated_data.get("notes", "")

        user = self.context["request"].user
 
        with transaction.atomic():
            updated = Item.objects.filter(
                pk=item.pk,
                quantity_available__gte=quantity,
            ).update(quantity_available=F("quantity_available") - quantity)
 
            if updated == 0:
                raise serializers.ValidationError(
                    {
                        "quantity": (
                            f"Stock for '{item.name}' changed concurrently. "
                            "Please retry."
                        )
                    }
                )
 
            recipient, _ = Recipient.objects.get_or_create(
                name__iexact=issued_to,
                department__iexact=department,
                defaults={"name": issued_to, "department": department},
            )
 
            issuance = Issuance.objects.create(
                item=item,
                recipient=recipient,
                quantity=quantity,
                issued_by=user,
                notes=notes,
            )
 
        item.refresh_from_db()
 
        logger.info(
            "Issuance #%d created: %dx %s → %s (%s) by user %s",
            issuance.pk,
            quantity,
            item.name,
            recipient.name,
            department,
            user.username,
        )
 
        return issuance

class IssuanceReadSerializer(serializers.ModelSerializer):

    item_name = serializers.CharField(source="item.name", read_only=True)
    isued_to = serializers.CharField(source="recipient.name", read_only=True)
    department = serializers.CharField(source="recipient.department", read_only=True)
    issued_by = serializers.CharField(source="issued_by.username", read_only=True)

    class Meta:
        model = Issuance
        fields = [
            "id", "item_name", "quantity", "issued_to", "department", "issued_by", "notes", "created_at"
        ]
        read_only_fields = fields
