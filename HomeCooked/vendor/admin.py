from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(RestaurantCategory)
admin.site.register(Restaurant)
admin.site.register(Dish)
admin.site.register(SubscriptionPlan)
admin.site.register(MenuPackage)
admin.site.register(OrderStatus)
# admin.site.register(Remark)