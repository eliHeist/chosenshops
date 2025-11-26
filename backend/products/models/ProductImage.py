from django.db import models


class ProductImage(models.Model):
    product = models.ForeignKey("products.Product", on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products")

    def __str__(self):
        return f"{self.product.name} image"