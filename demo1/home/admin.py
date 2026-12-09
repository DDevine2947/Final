from django.contrib import admin
from .models import Category, Subcategory, Product, Order, OrderItem, Review
# Register your models here.

admin.site.register(Category)
admin.site.register(Subcategory)
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Review)