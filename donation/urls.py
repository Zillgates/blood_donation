from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Patient routes
    path('patient/dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('patient/request-blood/', views.request_blood, name='request_blood'),
    path('patient/my-requests/', views.my_requests, name='my_requests'),
    
    # Donor routes
    path('donor/dashboard/', views.donor_dashboard, name='donor_dashboard'),
    path('donor/available-requests/', views.available_requests, name='available_requests'),
    path('donor/donate/<int:request_id>/', views.donate_blood, name='donate_blood'),
    path('donor/my-donations/', views.my_donations, name='my_donations'),
    
    # Hospital routes
    path('hospital/dashboard/', views.hospital_dashboard, name='hospital_dashboard'),
    path('hospital/verify-requests/', views.verify_requests, name='verify_requests'),
    path('hospital/verify-request/<int:request_id>/<str:action>/', 
         views.verify_request_action, name='verify_request_action'),
]