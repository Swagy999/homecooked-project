from django.urls import path
from .views import *

urlpatterns = [
    # path('dish_detail/<int:rest_id>/', dish_detail, name='dish_detail'),
    path('detail/<int:rest_id>', restaurant_menu, name='restaurant_menu'),
    path('all_vendors/', all_restaurants, name='all_restaurants'),
    path('register_vendor/', vendor_register, name='vendor_register'),
    path('login/', vendor_login, name='vendor_login'),
    path('logout/', vendor_logout, name='vendor_logout'),
    path('home/', vendor_home, name='vendor_home'),
    path('dish/edit/<int:dish_id>/', dish_edit, name='dish_edit'),
    path('dish/delete/<int:dish_id>/', dish_delete, name='dish_delete'),
    path('add_dish/', add_dish, name='add_dish'),
]
