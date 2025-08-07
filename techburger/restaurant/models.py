from django.db import models
from django.contrib.auth.models import AbstractUser
import math

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (('customer', 'Customer'), ('manager', 'Manager'),)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='customer')

class Ingredient(models.Model):
    name = models.CharField(max_length=100, unique=True)
    stock = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=20, help_text="e.g., pieces, grams, slices")
    def __str__(self): return f"{self.name} ({self.stock} {self.unit})"

class Burger(models.Model):
    name = models.CharField(max_length=100, unique=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='burger_images/', blank=True, null=True)
    low_stock_threshold = models.PositiveIntegerField(default=5)
    ingredients = models.ManyToManyField(Ingredient, through='RecipeItem')
    def __str__(self): return self.name
    def get_makeable_quantity(self):
        if not self.recipeitem_set.exists(): return 0
        quantities = [(item.ingredient.stock // item.quantity) for item in self.recipeitem_set.all() if item.quantity > 0]
        return min(quantities) if quantities else 0

class RecipeItem(models.Model):
    burger = models.ForeignKey(Burger, on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    class Meta: unique_together = ('burger', 'ingredient')
    def __str__(self): return f"{self.quantity} {self.ingredient.unit} of {self.ingredient.name} for {self.burger.name}"

class Order(models.Model):
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Pending')
    def __str__(self): return f"Order #{self.id} by {self.customer.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    burger = models.ForeignKey(Burger, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    def __str__(self): return f"{self.quantity}x {self.burger.name} for Order #{self.order.id}"

class Notification(models.Model):
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.message
