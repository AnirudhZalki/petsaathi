from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
        # General
        path('', views.home, name='home'),
        path('signup/', views.signup, name='signup'),
        path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
        path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),

        # Dashboard & Pet Management
        path('dashboard/', views.dashboard, name='dashboard'),
        path('add-pet/', views.add_pet, name='add_pet'),
        path('pet/<int:pk>/toggle-lost/', views.toggle_lost_status, name='toggle_lost_status'),
        path('pet/<int:pk>/reports/', views.view_reports, name='view_reports'),

        # Public (The QR Link)
        path('p/<uuid:public_id>/', views.public_profile, name='public_profile'),
    ]