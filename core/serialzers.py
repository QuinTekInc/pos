
from rest_framework.serializers import ModelSerializer 
from .models import *

class ProductSerializer(ModelSerializer):
    class Meta:
        model = Product
        fields = ['__all__']


class StockSeralizer(ModelSerializer):
    class Meta: 
        model = Stock
        fields = ['__all__']



class SaleSerializer(ModelSerializer):
    class Meta:
        model = Sale
        fields = ['__all__']



class SaleItemSerializer(ModelSerializer):
    class Meta: 
        model = SaleItem 
        fields = ['__all__']
