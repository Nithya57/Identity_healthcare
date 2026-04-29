# healthcare/urls.py

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('', include('accounts.urls')),  # ← FIRST
    path('admin/', admin.site.urls),     # ← LAST
]