from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from vendor.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),  # Home Page
    path('customer/', include('customer.urls')),
    path('vendor/', include('vendor.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
