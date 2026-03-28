from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db import transaction
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login, logout ,authenticate
from django.contrib.auth.decorators import login_required
from .models import *
from vendor.models import Dish, OrderStatus, SubscriptionPlan
from django.http import JsonResponse
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from django.urls import reverse

# Create your views here.
def register(request):
    if request.method == 'POST':
        try:
            with transaction.atomic():
                first_name = request.POST.get("first_name")
                last_name = request.POST.get("last_name")
                username = request.POST.get('username')
                email = request.POST.get('email')
                password1 = request.POST.get('password1')
                password2 = request.POST.get('password2')
                telephone = request.POST.get('telephone')
                address = request.POST.get('address')
                profile_image = request.FILES.get('profile_image')

                # Validate password
                if password1 != password2:
                    messages.error(request, "Passwords do not match!")
                    return render(request, 'customer/register.html')

                # Check if username already exists
                if User.objects.filter(username=username).exists():
                    messages.error(request, 'This username already exists!')
                    return render(request, 'customer/register.html')

                # Check if telephone is already registered
                if Customer.objects.filter(telephone=telephone).exists():
                    messages.error(request, 'This telephone number is already in use!')
                    return render(request, 'customer/register.html')

                # Check if email is already registered
                if User.objects.filter(email=email).exists():
                    messages.error(request, 'This email is already registered!')
                    return render(request, 'customer/register.html')

                # Create the user
                user = User.objects.create_user(
                    username=username, 
                    email=email, 
                    password=password1,
                    first_name=first_name, 
                    last_name=last_name
                )

                # Create the customer profile
                Customer.objects.create(
                    user=user,
                    username=username,
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    telephone=telephone,
                    address=address,
                    profile_image=profile_image
                )

                messages.success(request, "Registration Successful! Please log in.")
                return render(request, 'customer/login.html')

        except Exception as e:
            messages.error(request, f"Registration failed: {str(e)}")
            return render(request, 'customer/register.html')

    return render(request, 'customer/register.html')
 
    
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
            return render(request, 'customer/login.html')

    return render(request, 'customer/login.html')

@login_required
def profile(request):
    user = request.user
    print('user: ', user)
    customer = Customer.objects.get(user = user)
    subscriptions = Subscription.objects.filter(customer=customer).select_related('plan')
    return render(request, 'customer/profile.html', {'customer': customer, 'subscriptions': subscriptions})


@login_required
def edit_profile(request):
    user = request.user

    try:
        customer = Customer.objects.get(user=user)
        subscriptions = Subscription.objects.filter(customer=customer).select_related('plan')

        if request.method == "POST":
            first_name = request.POST.get("first_name")
            last_name = request.POST.get("last_name")
            username = request.POST.get("username")
            email = request.POST.get("email")
            telephone = request.POST.get("telephone")
            address = request.POST.get("address")
            pincode = request.POST.get("pincode")
            password = request.POST.get("password")
            profile_image = request.FILES.get("profile_image")

            # Validate username and email uniqueness
            if User.objects.exclude(id=user.id).filter(username=username).exists():
                messages.error(request, "This username is already taken!")
                return render(request, "customer/edit_profile.html", {'customer': customer, 'subscriptions': subscriptions})

            if Customer.objects.exclude(id=customer.id).filter(email=email).exists():
                messages.error(request, "This email is already registered!")
                return render(request, "customer/edit_profile.html", {'customer': customer, 'subscriptions': subscriptions})

            # Update user model fields
            user.username = username
            user.email = email
            user.first_name = first_name
            user.last_name = last_name
            user.save()

            # Update customer model fields
            customer.first_name = first_name
            customer.last_name = last_name
            customer.username = username
            customer.email = email
            customer.telephone = telephone
            customer.address = address
            customer.pincode = pincode

            # Update profile image if uploaded
            if profile_image:
                customer.profile_image = profile_image

            # Update password if provided
            if password:
                user.set_password(password)  # Hashes the new password before saving
                user.save()

            customer.save()

            messages.success(request, "Profile updated successfully!")
            return redirect("profile")  # Redirect to the profile page after updating
        
        # print(customer.address)

        return render(request, "customer/edit_profile.html", {'customer': customer, 'subscriptions': subscriptions})

    except Customer.DoesNotExist:
        messages.error(request, "Customer profile not found!")
        return redirect("profile")


def user_logout(request):
    if request.method == "POST":
        logout(request)
        return redirect('home')


def my_orders(request):
    user = request.user
    customer = Customer.objects.get(user=user)
    orders = Order.objects.filter(customer=customer)
    return render(request, "customer/my_orders.html", {"orders": orders})


def checkout(request, dish_id=None):
    user = request.user
    if dish_id:
        dish = get_object_or_404(Dish, dish_id=dish_id)

        checkout_dish = Checkout.objects.filter(user=user, dish=dish).first()

        if checkout_dish:
            checkout_dish.quantity += 1
            checkout_dish.price = checkout_dish.quantity * dish.price
            checkout_dish.save()
        else:
            Checkout.objects.create(user=user, dish=dish, quantity=1, price=dish.price)

    cart = Checkout.objects.filter(user=user)
    total_price = sum(item.price for item in cart)

    return render(request, "customer/checkout.html", {"total_price": total_price, "cart": cart})


def update_quantity(request):
    """Handles AJAX requests to update quantity in DB"""
    if request.method == "POST":
        dish_id = request.POST.get("dish_id")
        quantity = int(request.POST.get("quantity"))

        checkout_dish = get_object_or_404(Checkout, id=dish_id)
        checkout_dish.quantity = quantity
        checkout_dish.price = checkout_dish.quantity * checkout_dish.dish.price
        checkout_dish.save()

        # Recalculate total price
        cart = Checkout.objects.filter(user=checkout_dish.user)
        total_price = sum(item.price for item in cart)

        return JsonResponse({"success": True, "quantity": checkout_dish.quantity, "total_price": total_price})

    return JsonResponse({"success": False})


def place_order(request):
    """Handles order placement by moving cart items to Order model"""
    if request.method == "POST":
        user = request.user
        cart_items = Checkout.objects.filter(user=user)
        customer = get_object_or_404(Customer, user=user)
        default_status = get_object_or_404(OrderStatus, order_status="pending")

        if cart_items.exists():
            for item in cart_items:
                order = Order.objects.create(
                    customer=customer,
                    dish=item.dish,
                    price=item.price,
                    quantity=item.quantity,
                    status=default_status,
                )

            # Clear the cart after placing the order
            cart_items.delete()
            return JsonResponse({
                "success": True,
                "message": "Order placed successfully!",
                "redirect_url": "/customer/my_orders/",
            })

        return JsonResponse({"success": False, "message": "Cart is empty!"})

    return JsonResponse({"success": False, "message": "Invalid request!"})


def remove_item(request):
    """Handles item removal from cart and updates total price"""
    if request.method == "POST":
        dish_id = request.POST.get("dish_id")
        checkout_dish = get_object_or_404(Checkout, id=dish_id, user=request.user)

        # Delete the item
        checkout_dish.delete()

        # Recalculate total price
        cart = Checkout.objects.filter(user=request.user)
        total_price = sum(item.price for item in cart)

        return JsonResponse({"success": True, "message": "Item removed successfully!", "total_price": total_price})

    return JsonResponse({"success": False, "message": "Invalid request!"})


@login_required
def subscribe(request, plan_id):
    """Displays subscription details and handles subscription creation upon payment"""
    user = request.user
    customer = get_object_or_404(Customer, user=user)
    plan = get_object_or_404(SubscriptionPlan, sub_plan_id=plan_id)

    # Check if the user already has an active subscription
    existing_subscription = Subscription.objects.filter(customer=customer, status="active").first()

    if request.method == "POST":  # Handle "Proceed to Payment" action
        if existing_subscription:
            return JsonResponse({"success": False, "message": "You already have an active subscription!"})

        # Set start date as today and calculate end date as next month's same day
        start_date = date.today()
        end_date = start_date + relativedelta(months=1)

        # Create the subscription
        Subscription.objects.create(
            customer=customer,
            plan=plan,
            start_date=start_date,
            end_date=end_date,
            status="active"
        )

        return JsonResponse({
            "success": True,
            "message": f"Successfully subscribed to {plan.name}! Your subscription will end on {end_date}.",
            "redirect_url": reverse("profile")
        })

    # Render the subscribe page with plan details
    return render(request, "customer/subscribe.html", {"customer": customer, "plan": plan, "existing_subscription": existing_subscription})
