from django.urls import path
from . import views

urlpatterns = [

    path('', views.HomeView.as_view(), name='home'),

    path('add-a-food/', views.AddFoodView.as_view(), name='add-a-food'),
    path('foods/manage/', views.FoodListView.as_view(), name='foodlist'),
    path('food/<uuid:uuid>/', views.FoodDetailsView.as_view(), name='food-detail'),
    path('food/edit/<uuid:uuid>/', views.FoodEditView.as_view(), name='food-edit'),
    path('food/delete/<uuid:uuid>/', views.FoodDeleteView.as_view(), name='food-delete'),
    path('wishlist/', views.WishListView.as_view(), name='wishlist'),
    path('wishlist/add/<uuid:uuid>/', views.AddtoWishlist.as_view(), name='add-wishlist'),
    path('wishlist/remove/<uuid:uuid>/', views.RemovefromWishlist.as_view(), name='remove-wishlist'),
    path('cart/', views.CartListView.as_view(), name='cart-list'),
    path('cart/add/<uuid:uuid>/', views.AddToCart.as_view(), name='add-cart'),
    path('cart/remove/<uuid:uuid>/', views.RemovefromCart.as_view(), name='remove-cart'),
    path('buy-now/<uuid:uuid>/', views.BuyNowView.as_view(), name='buy-now'),
    path('checkout/', views.CheckoutView.as_view(), name='checkout'),
    path('order/place/<uuid:uuid>/', views.OrderPlacedView.as_view(), name='order-placed'),
    path('menu/', views.MenuView.as_view(), name='menu'),
    path("orders/",views.OrderListView.as_view(),name="order-list" ),
    path("orders/<uuid:uuid>/tracking/", views.OrderTrackingView.as_view(), name="order-tracking"),

]
