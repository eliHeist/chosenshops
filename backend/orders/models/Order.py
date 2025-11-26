from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone


User = get_user_model()


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending_verification", "Pending Verification"),
        ("verified", "Verified"),
        ("out_for_delivery", "Out For Delivery"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
        ("failed", "Failed Delivery"),
    ]

    order_number = models.CharField(max_length=30, unique=True, blank=True)
    created_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL
    )

    customer_name = models.CharField(max_length=255)
    customer_phone = models.CharField(max_length=20)
    customer_email = models.CharField(max_length=255, null=True, blank=True)
    customer_location = models.TextField(blank=True)
    note = models.TextField(blank=True)

    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="pending_verification")

    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.order_number
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_order_number():
        today = timezone.now().strftime("%Y%m%d")
        prefix = f"ORD{today}"

        from .Order import Order
        count = Order.objects.filter(
            order_number__startswith=prefix
        ).count() + 1

        return f"{prefix}{str(count).zfill(2)}"

