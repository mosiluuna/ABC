from tkinter.font import names

from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

urlpatterns=[
    path('',views.index,name='index'),
    path('shop',views.shop,name='shop'),
    path('categories',views.categories,name='categories'),
    path('newarrivals',views.newarrivals,name='newarrivals'),
    path('sale',views.sale,name='sale'),
    path('about',views.about,name='about'),
    path('clothing',views.clothing,name='clothing'),
    path('accessories',views.accessories,name='accessories'),
    path('footwear',views.footwear,name='footwear'),
    path('bags',views.bags,name='bags'),
    path('jewellery',views.jewellery,name='jewellery'),
    path('watches',views.watches,name='watches'),
    path('subscribe',views.subscribe_newsletter, name='subscribe_newsletter'),
    path('product/<int:id>/',views.minimal_leather, name='minimal_leather'),
    path('cart/',views.cart_view,name='cart'),
    path('cart/add/<int:product_id>/',views.add_to_cart,name='add_to_cart'),
    path('cart/remove/<int:product_id>/',views.remove_cart,name='remove_cart'),
    path('cart/remove_item/<int:product_id>/',views.remove_cart_item,name='remove_cart_item'),
    path('contact',views.contact,name='contact'),
    path('register',views.register,name='register'),
    path('login',views.login,name='login'),
    path('logout',views.logout,name='logout'),
    path('checkout', views.checkout, name='checkout'),
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),
    path('my-orders', views.my_orders, name='my_orders'),
    path('payment/<int:order_id>/', views.payment_page, name='payment_page'),
    path('confirm-order/<int:order_id>/', views.confirm_order, name='confirm_order'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('track-order/<int:order_id>/', views.track_order, name='track_order'),
]

if settings.DEBUG:
    urlpatterns += static( settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)