"""
URL configuration for srsproject project.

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
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home_view, name='home'),
    path('demo/', views.demo_view, name='demo'),
    path('how-it-works/', views.how_it_works_view, name='how_it_works'),
    path('pricing/', views.pricing_view, name='pricing'),
    path('contact/', views.contact_view, name='contact'),
    path('room/', views.room_view, name='room'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('medicine/<str:medicine_id>/', views.medicine_detail_view, name='medicine_detail'),
    path('add-medicine/', views.add_medicine_view, name='add_medicine'),
    path('add-reminder/', views.add_reminder_view, name='add_reminder'),
    path('api/check-reminders/', views.check_reminders, name='check_reminders'),
    path('api/chat/', views.chat_api, name='chat_api'),
    path('api/deepseek-chat/', views.deepseek_chat_api, name='deepseek_chat_api'),
    path('medicine-search/', views.medicine_search_view, name='medicine_search'),
    path('profile/', views.profile_view, name='profile'),
    path('settings/', views.settings_view, name='settings'),
]
