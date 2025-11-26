from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=255)
    brand = models.ForeignKey("products.Brand", on_delete=models.CASCADE, related_name="products")
    thumbnail = models.ImageField(upload_to="products/thumbnails", blank=True, null=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=0)
    stock = models.IntegerField(default=0)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
