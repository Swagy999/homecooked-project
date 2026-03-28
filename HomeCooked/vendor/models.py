from django.db import models
from django.contrib.auth.models import User

# Restaurant Category
class RestaurantCategory(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

# Restaurant Model
class Restaurant(models.Model):
    rest_id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, blank=True, null=True)
    category = models.ForeignKey("RestaurantCategory", on_delete=models.CASCADE, related_name="restaurants")
    first_name = models.CharField(max_length=255, blank=True, null=True)
    last_name = models.CharField(max_length=255, blank=True, null=True)
    shop_name = models.CharField(max_length=255, unique=True) 
    username = models.CharField(max_length=255, unique=True, null=True, blank=True)
    password = models.CharField(max_length=50, null=True, blank=True)
    pincode = models.CharField(max_length=10, blank=True, null=True)
    url = models.URLField(max_length=255, blank=True, null=True)
    opening_hour = models.TimeField()
    closing_hour = models.TimeField()
    address = models.TextField()
    profile_image = models.ImageField(upload_to="vendors_profile_image/", blank=True, null=True)
    rest_image = models.ImageField(upload_to="restaurant_images/", blank=True, null=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.shop_name

# Dish Model
class Dish(models.Model):
    dish_id = models.AutoField(primary_key=True)
    rest_id = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="dishes")
    title = models.CharField(max_length=255)
    slogan = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to="dishes/")
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.title} - {self.rest_id.shop_name}"

# Subscription Plan Model
class SubscriptionPlan(models.Model):
    sub_plan_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name


# Menu Package Model
class MenuPackage(models.Model):
    DAY_CHOICES = [
        ("Monday", "Monday"),
        ("Tuesday", "Tuesday"),
        ("Wednesday", "Wednesday"),
        ("Thursday", "Thursday"),
        ("Friday", "Friday"),
        ("Saturday", "Saturday"),
        ("Sunday", "Sunday"),
    ]
    MEAL_TYPE_CHOICES = [
        ("veg", "Veg"),
        ("non-veg", "Non-Veg"),
    ]
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    meal_type = models.CharField(max_length=10, choices=MEAL_TYPE_CHOICES)
    lunch = models.TextField()
    dinner = models.TextField()

    def __str__(self):
        return f"{self.day} - {self.meal_type}"


class OrderStatus(models.Model):
    order_id = models.AutoField(primary_key=True)
    ORDER_STATUSES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("on_transit", "On Transit"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]
    order_status = models.CharField(max_length=20, choices=ORDER_STATUSES, default="") 

    def __str__(self):
        return f"Order {self.order_id} - {self.get_order_status_display()}"


class Remark(models.Model):
    remark_id = models.AutoField(primary_key=True)
    order = models.ForeignKey("customer.Order", on_delete=models.CASCADE, related_name="remarks")
    status = models.ForeignKey(OrderStatus, on_delete=models.CASCADE, related_name="remarks")
    comment = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Remark {self.remark_id} on Order {self.order.order_id} - {self.status.get_order_status_display()}"

    
