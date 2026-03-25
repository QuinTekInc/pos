from django.contrib import admin
from .models import Product, Sale, SaleItem

# Register your models here.
for model in (Product, Sale, SaleItem):
    admin.site.register(model)