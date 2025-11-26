from django.db import models


class Delivery(models.Model):
    STATUS_CHOICES = [
        ("assigned", "Assigned"),
        ("on_route", "On Route"),
        ("delivered", "Delivered"),
        ("failed", "Failed"),
    ]

    order = models.OneToOneField("orders.Order", on_delete=models.CASCADE, related_name="delivery")
    courier_name = models.CharField(max_length=255)
    courier_phone = models.CharField(max_length=50)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="assigned")
    notes = models.TextField(blank=True)

    assigned_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Delivery for {self.order.reference}"
