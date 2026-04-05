from django.contrib import admin
from django.utils.html import format_html
from items.models import Item, Recipient

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "quantity_available",
        "stock_status",
        "description_preview",
        "updated_at",
        "created_at",
    ]
    list_display_links = ["name"]
    list_filter = ["created_at", "updated_at"]
    search_fields = ["name", "description"]
    readonly_fields = ["created_at", "updated_at"]
    list_per_page = 25
    ordering = ["name"]

    fieldsets = (
        (None, {
            "fields": ("name", "description"),
        }),
        ("Stock", {
            "fields": ("quantity_available",),
            "description": (
                "Current available stock. This value is decremented "
                "automatically when items are issued."
            ),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    @admin.display(description="Status", ordering="quantity_available")
    def stock_status(self, obj):
        if obj.quantity_available == 0:
            colour = "#dc3545"  # red
            label = "OUT OF STOCK"
        elif obj.quantity_available <= 5:
            colour = "#ffc107"  # amber
            label = "LOW STOCK"
        else:
            colour = "#28a745"  # green
            label = "IN STOCK"

        return format_html(
            '<span style="'
            "background-color: {}; color: white; padding: 3px 8px; "
            'border-radius: 3px; font-size: 11px; font-weight: bold;"'
            ">{}</span>",
            colour,
            label,
        )

    @admin.display(description="Description")
    def description_preview(self, obj):
        if not obj.description:
            return "—"
        if len(obj.description) > 60:
            return obj.description[:57] + "..."
        return obj.description

@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):

    list_display = [
        "name",
        "department",
        "email",
        "issuance_count",
        "created_at",
    ]
    list_display_links = ["name"]
    list_filter = ["department", "created_at"]
    search_fields = ["name", "department", "email"]
    readonly_fields = ["created_at"]
    list_per_page = 25
    ordering = ["name"]

    fieldsets = (
        (None, {
            "fields": ("name", "department", "email"),
        }),
        ("Timestamps", {
            "fields": ("created_at",),
            "classes": ("collapse",),
        }),
    )

    @admin.display(description="Issuances")
    def issuance_count(self, obj):
        return obj.issuances.count()

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.prefetch_related("issuances")