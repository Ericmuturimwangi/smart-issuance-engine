import re

from rest_framework import serializers

from items.models import Item, Recipient

NAME_PATTERN = re.compile(r"^[a-zA-Z0-9\s\-'./&]+$")
PERSON_NAME_PATTERN = re.compile(r"^[a-zA-Z\s\-'.]+$")

class ItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = Item
        fields = [
            "id",
            "name",
            "description",
            "quantity_available",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Item name must not be blank.")
        if len(value) > 255:
            raise serializers.ValidationError("Item name must be 255 characters or fewer.")
        if not NAME_PATTERN.match(value):
            raise serializers.ValidationError(
                "Item name contains invalid characters. "
                "Only letters, numbers, spaces, hyphens, apostrophes, "
                "periods, slashes, and ampersands are allowed."
            )
        qs = Item.objects.filter(name__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                f"An item with the name '{value}' already exists."
            )
        return value

    def validate_quantity_available(self, value: int) -> int:
        if value < 0:
            raise serializers.ValidationError("Stock quantity cannot be negative.")
        return value

    def validate_description(self, value: str) -> str:
        value = value.strip()
        if len(value) > 2000:
            raise serializers.ValidationError(
                "Description must be 2000 characters or fewer."
            )
        return value

class ItemListSerializer(serializers.ModelSerializer):

    is_in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Item
        fields = [
            "id",
            "name",
            "quantity_available",
            "is_in_stock",
            "updated_at",
        ]
        read_only_fields = fields

class RecipientSerializer(serializers.ModelSerializer):

    class Meta:
        model = Recipient
        fields = [
            "id",
            "name",
            "department",
            "email",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Recipient name must not be blank.")
        if not PERSON_NAME_PATTERN.match(value):
            raise serializers.ValidationError(
                "Name contains invalid characters. "
                "Only letters, spaces, hyphens, apostrophes, and periods are allowed."
            )
        return value

    def validate_department(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Department must not be blank.")
        if len(value) > 255:
            raise serializers.ValidationError(
                "Department must be 255 characters or fewer."
            )
        return value

    def validate(self, attrs):
        name = attrs.get("name", getattr(self.instance, "name", ""))
        department = attrs.get("department", getattr(self.instance, "department", ""))

        qs = Recipient.objects.filter(
            name__iexact=name,
            department__iexact=department,
        )
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                {
                    "non_field_errors": [
                        f"A recipient named '{name}' already exists "
                        f"in department '{department}'."
                    ]
                }
            )
        return attrs

class RecipientListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Recipient
        fields = ["id", "name", "department", "created_at"]
        read_only_fields = fields