from django.contrib import admin
from issuances.models import Issuance
 
@admin.register(Issuance)
class IssuanceAdmin(admin.ModelAdmin):
    list_display = ["id", "item", "quantity", "recipient", "issued_by", "status", "issued_at"]
    search_fields = ["item__name", "recipient__name"]
    list_filter = ["issued_at", "status", "item"]
    readonly_fields = ["issued_at", "updated_at"]
    raw_id_fields = ["item", "recipient", "issued_by"]
 
