from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from vendor.models import Dish


# Create your models here.    
class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, blank=True, null=True)
    first_name = models.CharField(max_length=255, null=True, blank=True)
    last_name = models.CharField(max_length=255, null=True, blank=True)
    username = models.CharField(max_length=30, unique=True)
    email = models.EmailField(max_length=50, unique=True)
    password = models.CharField(max_length=128)
    profile_image = models.ImageField(upload_to="customer_profile", null=True, blank=True)
    telephone = models.CharField(max_length=20, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    pincode = models.CharField(max_length=10, default="654567")
    status = models.BooleanField(default=True)
    date_added = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        """Ensure the password is hashed before saving, but prevent double hashing."""
        if not self.password.startswith("pbkdf2_sha256$"):  # Check if already hashed
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name or ''} {self.last_name or ''}".strip() or self.email
    

# Subsciption Model    
class Subscription(models.Model):
    sub_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey("vendor.SubscriptionPlan", on_delete=models.CASCADE, related_name="subscriptions")
    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField()
    
    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    
    def __str__(self):
        return f"{self.customer.username} - {self.plan.name}"


# Order Model
class Order(models.Model):
    order_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey("Customer", on_delete=models.CASCADE, related_name="orders")
    order_date = models.DateTimeField(auto_now_add=True)   
    status = models.ForeignKey("vendor.OrderStatus", on_delete=models.CASCADE, related_name="orders")
    dish = models.ForeignKey("vendor.Dish", on_delete=models.CASCADE, related_name="orders")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"Order {self.order_id} - {self.customer} - {self.dish} - {self.status}"


class Checkout(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.IntegerField(default=0)
                                                                             