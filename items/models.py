from django.db import models
from django.core.validators import MinValueValidator

class Item(models.Model):

    name = models.CharField(
        max_length=255,
        unique=True,
        db_index = True,
        help_text = "Canonical item name"
    )

    description = models.TextField(blank=True, default="")
    quantity_available = models.PositiveIntegerField(
        default = 0,
        validators = [MinValueValidator(0)],
        help_text = "Current stock count. Must never go negative"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} (stock: {self.quantity_available})"
 
    @property
    def is_in_stock(self) -> bool:
        return self.quantity_available > 0


class Recipient(models.Model):

    name = models.CharField(max_length=255, db_index=True)
    department = models.CharField(max_length=255, db_index=True)
    email = models.EmailField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields = ["name", "department"],
                name = "unique_recipient_per_department",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.department})"

    
    

   

    