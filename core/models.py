from django.db import models
import uuid
# Create your models here.



class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, unique=True)
    name = models.TextField(max_length=255, default='', null=True)
    price = models.FloatField(default=0)
    quantity = models.IntegerField(default=0)


    def toMap(self):
        return {
            'product_id': self.id, 
            'product_name': self.name, 
            'price': self.price, 
            'quantity': self.quantity
        }
    

#this models stores the stock history of a product
class Stock(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, unique=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stocks')
    quantity_added = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def toMap(self):
        return {
            'stock_id': self.id, 
            'product_id': self.product.id, 
            'quantity': self.quantity_added,
            'created_at': self.created_at,
            'updated_at': self.created_at,
        }

    

class Sale(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, unique=True)
    date_created = models.DateTimeField(auto_now_add=True)
    last_edited = models.DateTimeField(auto_now=True)
    customer_name = models.TextField(max_length=255, default='')
    phone_number = models.TextField(max_length=255, default='')

    def toMap(self, include_items = False):

        sale_items = self.sale_items

        total_amount = 0

        sale_map = {
            'sale_id': self.id, 
            'date_created': self.date_created,
            'last_edited': self.last_edited,
            'customer_name': self.customer_name,
            'phone_number': self.phone_number,
            'total_amount': sum(SaleItem.objects.filter(sale=self).values_list('amount', flat=True)),
        }

        if include_items:
            sale_map['sale_items'] = [sale_item.toMap() for sale_item in sale_items]
            pass

        return sale_map 



class SaleItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, unique=True)
    sale = models.ForeignKey(Sale, related_name="sale_items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name='sale_items', null=True, blank=True,  on_delete=models.SET_NULL)
    price = models.FloatField(null=False)
    quantity = models.IntegerField(default=0)
    amount = models.FloatField(default=0)


    def toMap(self):
        return {
            'item_id': self.id, 
            'sale_id': self.sale.id,
            'product_id': self.product.id if self.product else "Unknown",
            'product_name': self.product.name if self.product else "Deleted Product", 
            'quantity': self.quantity,
            'price': self.price, 
            'amount': self.amount,
            'customer_name': self.sale.customer_name
        }

