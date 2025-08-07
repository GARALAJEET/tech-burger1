from django.contrib import admin
from .models import CustomUser, Ingredient, Burger, RecipeItem, Order, OrderItem, Notification

admin.site.register(CustomUser)
admin.site.register(Ingredient)
admin.site.register(Burger)
admin.site.register(RecipeItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Notification)
