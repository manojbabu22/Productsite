from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView


urlpatterns = [
    path('', views.home, name='home'),
    path('category/<int:category_id>/', views.product_list, name='product_list'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart_view'),
    path('remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('increment/<int:product_id>/', views.increment_cart, name='increment_cart'),
    path('decrement/<int:product_id>/', views.decrement_cart, name='decrement_cart'),
    path('register/', views.register, name='register'),
    path('accounts/logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('checkout/', views.checkout, name='checkout'),
    path('products/', views.product_list, name='all_products'),
    path('search/', views.search_products, name='search_products'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('track-order/<int:order_id>/', views.track_order, name='track_order'),
    path('delete-order/<int:order_id>/', views.delete_order, name='delete_order'),
    
]
