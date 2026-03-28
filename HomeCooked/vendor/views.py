from django.shortcuts import get_object_or_404, render, get_list_or_404
from .models import *
from django.db.models import Count, Q


from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login, logout ,authenticate
from django.contrib.auth.decorators import login_required

# Create your views here.
def home(request):
    """Home view: Fetches popular dishes, vendor specialties, and restaurant categories."""
    popular_dishes = Dish.objects.all()[:6]

    # vendor_specialties = Dish.objects.select_related('rest_id')
    # vendor_specialties = Dish.objects.select_related('rest_id').distinct('rest_id')

    # print('vendor specialities: ', vendor_specialties)

    unique_restaurants = Dish.objects.values('rest_id').distinct().order_by('?')[:3]

    # Step 2: Get 1 random dish from each selected restaurant
    selected_dishes = []
    for restaurant in unique_restaurants:
        dish = Dish.objects.filter(rest_id=restaurant['rest_id']).order_by('?').first()
        if dish:
            selected_dishes.append(dish)

    # Get all restaurant categories
    categories = RestaurantCategory.objects.all()

    DAY_ORDER = {
        "Monday": 1,
        "Tuesday": 2,
        "Wednesday": 3,
        "Thursday": 4,
        "Friday": 5,
        "Saturday": 6,
        "Sunday": 7,
    }

    veg_menu = sorted(MenuPackage.objects.filter(meal_type="veg"), key=lambda x: DAY_ORDER[x.day])
    non_veg_menu = sorted(MenuPackage.objects.filter(meal_type="non-veg"), key=lambda x: DAY_ORDER[x.day])

    # Get all restaurants
    restaurants = Restaurant.objects.all()

    subscription_plans = SubscriptionPlan.objects.all()

    responseData = {
        "popular_dishes": popular_dishes,
        "vendor_specialties": selected_dishes,
        "veg_menu": veg_menu,
        "non_veg_menu": non_veg_menu,
        "categories": categories,
        "restaurants": restaurants,
        "subscription_plans": subscription_plans,
    }
    # print('responseData: ', responseData)

    return render(request, "home.html", responseData)

def all_restaurants(request):
    query = request.GET.get("q", "")
    restaurants = Restaurant.objects.all()

    if query:
        restaurants = restaurants.filter(
            Q(shop_name__icontains=query) | Q(pincode__icontains=query) | Q(address__icontains=query)
        )

    responseData = {
        "restaurants": restaurants,
    }
    return render(request, "all_restaurants.html", responseData)

def restaurant_menu(request, rest_id):
    restaurant = get_object_or_404(Restaurant, rest_id=rest_id)
    dishes = Dish.objects.filter(rest_id=rest_id)
    responseData = {
        'restaurant': restaurant, 
        'dishes': dishes
    }
    return render(request, 'restaurant_menu.html', responseData)

def dish_edit(request, dish_id):
    dish = Dish.objects.get(dish_id=dish_id)
    if request.method == 'POST':
        dish.title = request.POST.get('title')
        dish.slogan = request.POST.get('slogan')
        image = request.FILES.get('image')
        dish.price = request.POST.get('price') 

        dish.image = image if image else dish.image

        dish.save()
        return redirect('vendor_home')
    return render(request, 'vendor/dish_edit.html', {'dish': dish})

def add_dish(request):
    if request.method == 'POST':
        user = request.user
        rest_id = Restaurant.objects.get(user=user)
        title = request.POST.get('title')
        slogan = request.POST.get('slogan')
        image = request.FILES.get('image')
        price = request.POST.get('price')

        Dish.objects.create(
            rest_id = rest_id,
            title = title,
            slogan = slogan,
            image = image,
            price = price
        )
        return redirect('vendor_home')
    return render(request, 'vendor/add_dish.html')

def vendor_register(request):
    categories = RestaurantCategory.objects.all()
    if request.method == 'POST':
        try:
            with transaction.atomic():
                first_name = request.POST.get("first_name")
                last_name = request.POST.get("last_name")
                shop_name = request.POST.get('shop_name')
                category = request.POST.get('category')
                username = request.POST.get('username')              
                password1 = request.POST.get('password1')
                password2 = request.POST.get('password2')
                pincode = request.POST.get('pincode')
                url = request.POST.get('url')
                opening_hour = request.POST.get('opening_hour')
                closing_hour = request.POST.get('closing_hour')
                address = request.POST.get('address')
                profile_image = request.FILES.get('profile_image')
                restaurant_image = request.FILES.get('restaurant_image')
                
                category = RestaurantCategory.objects.get(id=category)

                # Validate password
                if password1 != password2:
                    messages.error(request, "Passwords do not match!")
                    return render(request, 'customer/register.html')

                # Check if shop_name already exists
                if Restaurant.objects.filter(shop_name=shop_name).exists():
                    messages.error(request, 'This shop already exists!')
                    return render(request, 'vendor/register_vendor.html')

                # Check if email is already registered
                if Restaurant.objects.filter(username=username).exists():
                    messages.error(request, 'This username is already registered!')
                    return render(request, 'vendor/register_vendor.html')

                # Create the user
                user = User.objects.create_user(
                    username=username,
                    first_name=first_name, 
                    last_name=last_name,
                    password=password1,
                )

                # Create the customer profile
                Restaurant.objects.create(
                    user=user,
                    category=category,
                    username=username,
                    first_name=first_name,
                    last_name=last_name,
                    shop_name=shop_name,
                    pincode=pincode,
                    url=url,
                    opening_hour=opening_hour,
                    closing_hour=closing_hour,
                    address=address,
                    profile_image=profile_image,
                    rest_image=restaurant_image
                )

                messages.success(request, "Registration Successful! Please log in.")
                return render(request, 'vendor/login_vendor.html')

        except Exception as e:
            messages.error(request, f"Registration failed: {str(e)}")
            return render(request, 'vendor/register_vendor.html')

    return render(request, 'vendor/register_vendor.html', {'categories': categories})

def vendor_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('vendor_home')
        else:
            messages.error(request, "Invalid username or password.")
            return render(request, 'vendor/login_vendor.html')

    return render(request, 'vendor/login_vendor.html')

def vendor_home(request):
    user = request.user
    restaurant = get_object_or_404(Restaurant, user=user)
    dishes = Dish.objects.filter(rest_id=restaurant.rest_id)
    responseData = {
        'restaurant': restaurant, 
        'dishes': dishes
    }
    return render(request, 'vendor/vendor_home.html', responseData)

def vendor_logout(request):
    if request.method == "POST":
        logout(request)
        return redirect('home')

@login_required
def dish_delete(request, dish_id):
    dish = Dish.objects.get(dish_id=dish_id)

    if request.method == "POST":
        dish.delete()
        return redirect('vendor_home')  # or wherever you want

    return render(request, 'vendor/confirm_delete.html', {'dish': dish})
