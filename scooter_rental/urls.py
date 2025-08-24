"""
URL configuration for scooter_rental project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rental.views import scooter_rental_list, customer_communications_list, ajax_save_customer_communication_field

urlpatterns = [
    path('admin/', admin.site.urls),
    path('scooters/', scooter_rental_list, name='scooter_rental_list'),
    path('communications/', customer_communications_list, name='customer_communications_list'),
    path('admin/rental/customercommunications/ajax_save/', ajax_save_customer_communication_field, name='ajax_save_customer_communication_field'),
    path('', scooter_rental_list, name='home'),  # Главная страница
]

# Добавляем обслуживание медиа файлов в режиме разработки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
