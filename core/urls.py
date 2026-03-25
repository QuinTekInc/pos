
from django.urls import path
from . import views

urlpatterns = [

    #authentication api endpoints
    path('login/', views.loginUser),
    path('update-auth-credentials/', views.updateAuthCredentials),

    #dashboard api endpoint
    path('dashboard-data/', views.getDashboardData),

    #product api endpoints
    path('all-products/', views.getProducts),
    path('add-product/', views.addProduct),
    path('update-product/', views.updateProduct),
    path('delete-product/<str:product_id>', views.deleteProduct),

    #product stock api endpoints
    path('product-stock-history/<str:product_id>', views.getStockHistory),
    path('add-product-stock/<str:product_id>', views.addProductStock),
    path('update-product-stock/<str:stock_id>', views.updateProductStock),
    path('delete-stock/<str:stock_id>', views.deleteStock),
    path('clear-product-stocks/<str:product_id>', views.clearProductStockHistory),

    path('all-sales/', views.getSales),
    path('add-sale/', views.addSale),

    #sales and sale item api endpoints.
    path('get-sale-items/<str:sale_id>', views.getSaleItems),
    path('add-sale-items/', views.addSaleItems),
    path('remove-sale-item/<str:sale_item_id>', views.removeSaleItem)
] 