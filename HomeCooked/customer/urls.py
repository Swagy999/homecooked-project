from django.urls import path
from .views import *

urlpatterns = [
    path('register/', register, name='register'),
    path("login/", user_login, name="login"),
    path("profile/", profile, name="profile"),
    path("profil/edit/", edit_profile, name="edit_profile"),
    path("logout/", user_logout, name="logout"),
    path("my_orders/", my_orders, name="my_orders"),
    path("checkout/<int:dish_id>", checkout, name="checkout"),
    path("checkout/", checkout, name="cart"),
    path("update-quantity/", update_quantity, name="update_quantity"),
    path("place-order/", place_order, name="place_order"),
    path("remove-item/", remove_item, name="remove_item"),
    path("subscribe/<int:plan_id>/", subscribe, name="subscribe"),
]