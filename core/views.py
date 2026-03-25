
from rest_framework.decorators import api_view 
from rest_framework.decorators import permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from .models import *
from rest_framework.status import *

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt

from .serialzers import  *

import django.utils.timezone


@authentication_classes([])
@permission_classes([AllowAny])
@api_view(["POST"])
def loginUser(request):

    username = request.data.get('username', '')
    password = request.data.get('password', '')

    if '' in (username, password):
        return Response({'message': 'Login Error'}, status=HTTP_406_NOT_ACCEPTABLE)
    
    user = authenticate(username=username, password=password)
    
    if user is None:
        return Response({'message': 'Incorrect username or password'}, status=HTTP_404_NOT_FOUND)

    login(request._request, user)


    token, _ = Token.objects.get_or_create(user=user)

    return Response({'token': token.key})




@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def logoutuser(request):
    logout(request._request)
    return Response({'message': 'Logged out'})


@api_view(['PATCH'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def updateAuthCredentials(request):

    ousername = request.data.get('username', None)
    opassword = request.data.get('username', None)

    nusername = request.data.get('nusername', None)
    npassword = request.data.get('npassword', None)
    
    user: User = request.user

    if user.username != ousername or not user.check_password(opassword):
        return Response({'message': 'Incorrect username or password'}, status=HTTP_400_BAD_REQUEST)
    
    
    user.username = nusername
    user.set_password(npassword)

    user.save()

    return Response({'message': 'Authentication credentials has been updated.'})


@api_view(['GET'])
def getDashboardData(request):

    #returns the daily sales.
    #get the current 
    sales = Sale.objects.filter(date_created=django.utils.timezone.now())

    daily_sales = sum([sale.total_amount for sale in sales])
    items_map = []

    sale_items_count: int = 0

    for sale in sales:
        sale_items = SaleItem.objects.filter(sale=sale)
        sale_items_count += sale_items.count()
        items_map.extend([sale_item.toMap() for sale_item in sale_items])

    products = Product.objects.filter(quantity__lt = 10) #products with their quantities less than 10

    outofstock_count = products.count()

    response_map = {
        'daily_sales_total_amount': daily_sales, 
        'sale_items_count': sale_items_count,
        'products_count': Product.objects.all().count(),
        'outofstock_products': outofstock_count,
        'daily_sale_items': items_map
    }
        
    return Response(response_map)



def getSaleItems(request):
    return Response()


@api_view(['GET'])
def getProducts(request):

    products = Product.objects.all()

    response_map = [product.toMap() for product in products]

    return Response(response_map)



@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
@api_view(['POST'])
def addProduct(request):

    if not request.data:
        return Response({'message': 'Body should not be empty'}, status=HTTP_400_BAD_REQUEST)
    
    if None in list(request.data.values()):
        return Response({'message': 'Values should not have null'}, status=HTTP_400_BAD_REQUEST)
    
    product = Product.objects.create( 
        name = request.data.get('product_name'),
        price = request.data.get('price'),
        quantity = request.data.get('quantity')
    )

    product.save() 


    #create a StockHistory object and add the current object to it.
    Stock.objects.create(  
        product=product, 
        quantity_added=product.quantity, 
    ).save()

    return Response(product.toMap())

@api_view(['PUT'])
def updateProduct(request):

    product_id = request.data.get('product_id', None)

    if not product_id:
        return Response({'message': 'Invalid product'}, status=HTTP_400_BAD_REQUEST)
    
    product = None

    try:
        product = Product.objects.get(id=product_id)
        product.name = request.data.get('product_name')
        product.price = request.data.get('price')
        product.save()
    except Product.DoesNotExist:
        return Response({'mesage': 'Product does not exist'}, status=HTTP_404_NOT_FOUND)

    return Response(product.toMap())


@api_view(['DELETE'])
def deleteProduct(request, product_id):
    
    try:
        product = Product.objects.get(id=product_id)
        product.delete()

        return Response({'mesage': f'{product_id} has been deleted!'})
    
    except Product.DoesNotExist:
        return Response({'mesage': 'Product does not exist'}, status=HTTP_404_NOT_FOUND)
    


#==================================================
# STOCK API ENDPOINTS
#==================================================

@api_view(['GET'])
def getStockHistory(request, product_id):
    
    try:
        product = Product.objects.get(id=product_id)

        product_stocks = Stock.objects.filter(product=product)

        return Response([stock.toMap() for stock in product_stocks])
    
    except Product.DoesNotExist: 
        return Response({'message': "Product does not exist"}, status=HTTP_404_NOT_FOUND)

@api_view(['POST'])
def addProductStock(request, product_id):

    
    product_filter = Product.objects.filter(id=product_id)

    if not product_filter.exists():
        return Response({'message': 'Product does not exist.'}, status=HTTP_404_NOT_FOUND)
    
    product = product_filter.first()

    stock = Stock.objects.create(  
        product = product,
        quantity_added = request.data.get('quantity'),
    )

    stock.save() 

    #add the stock to the current quantity of the product table.
    product.quantity = product.quantity + request.data.get('quantity')
    product.save()

    return Response(stock.toMap())


@api_view(['PUT'])
def updateProductStock(request, stock_id):


    #GET THE CURRENT VALUE

    #SUBTRACT FROM THE NEW VALUE

    #ADD THE RESULT TO THE PRODUCT QUANTITY IN THE PRODUDCT DATABASE.

    stock_filter = Stock.objects.filter(id=stock_id)

    if not stock_filter.exists():
        return Response({'message': 'Product does not exist.'}, status=HTTP_404_NOT_FOUND)
    

    stock = stock_filter.first()

    old_qty = stock.quantity_added
    new_qty = request.data.get('quantity')

    qty_diff = new_qty - old_qty 

    #actually update the stock.
    stock.quantity_added = new_qty
    stock.save()
    
    product = stock.product
    product.quantity = product.quantity + qty_diff
    product.save()

    return Response(stock.toMap())


@api_view(['DELETE'])
def deleteStock(request, stock_id):
    try:
        stock = Stock.objects.get(id=stock_id)
        stock.delete()

    except Stock.DoesNotExist:
        return Response({'message': 'Stock does not exits.'}, status=HTTP_404_NOT_FOUND)
    
    return Response({'message': f'Stock, {stock_id} has been deleted.'})


@api_view(['DELETE'])
def clearProductStockHistory(request, product_id):

    try:
        product = Product.objects.filter(id=product_id)
        stock = Stock.objects.filter(product=product)

        if stock.exists():
            stock.delete()

    except Product.DoesNotExist:
        return Response({'message': 'Product does not exist'}, status=HTTP_404_NOT_FOUND)

    return Response({'message': 'Product History has been cleared.'})


    

#==================================================
# SALES API
#==================================================


@api_view(['GET'])
def getSales(request):
    sales = Sale.objects.all()
    return Response([sale.toMap() for sale in sales])


@api_view(['POST'])
def addSale(request):
    
    sale = Sale.objects.create(
        customer_name = request.data.get('customer_name', ''),
        phone_number = request.data.get('phone_number', ''),
    )

    sale.save()

    return Response(sale.toMap())


@api_view(['GET'])
def getSaleItems(request, sale_id):
    try:
        sale = Sale.objects.get(id=sale_id)
        
        return Response([sale_item.toMap() for sale_item in sale.sale_items])
    
    except Sale.DoesNotExist:
        return Response({'message': f'Sale {sale_id}, does not exist'}, status=HTTP_404_NOT_FOUND)


@api_view(['POST'])
def addSaleItems(request):

    sale_id = request.data.get('sale_id', None)

    sale = None

    if sale_id is None:
        #create a new sale object with the current 
        sale = Sale.objects.create(
            customer_name = f'general_sale_{django.utils.timezone.now()}',
            phone_number = ''
        )
    else:
        sale = Sale.objects.get(id=sale_id)
        pass

    
    item_maps = request.data.get('sale_items', [])

    sale_items: list[SaleItem] = []

    for item_map in item_maps:

        product = Product.objects.filter(id=item_map.get('product_id'))

        sale_item, _ = SaleItem.objects.get_or_create(sale=sale,)
        sale_item.product = product
        sale_item. quantity=item_map.get('quantity', 0)
        sale_item.price=item_map.get('price')

        sale_item.save()

        sale_items.append(sale_item)
        pass


    return Response([item.toMap() for item in sale_items])


@api_view(["DELETE"])
def removeSaleItem(request, itemId):
    
    try:
        item = SaleItem.objects.get(id=itemId)
        item.delete()

        return Response({'message': 'Item has been deleted.'})

    except SaleItem.DoesNotExist: 
        return Response({'message', 'item does not found'}, status=HTTP_404_NOT_FOUND)
    


