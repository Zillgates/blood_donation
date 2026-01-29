from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .forms import UserRegisterForm, BloodRequestForm, DonationForm
from .models import UserProfile, Hospital, BloodRequest, Donation
from django.contrib.auth.models import User

def home(request):
    return render(request, 'donation/home.html')

def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'donation/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful!')
            
            # Redirect based on user type
            profile = user.userprofile
            if profile.user_type == 'patient':
                return redirect('patient_dashboard')
            elif profile.user_type == 'donor':
                return redirect('donor_dashboard')
            else:  # hospital staff
                return redirect('hospital_dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'donation/login.html')

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')

@login_required
def patient_dashboard(request):
    profile = request.user.userprofile
    if profile.user_type != 'patient':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    requests = BloodRequest.objects.filter(patient=request.user).order_by('-requested_date')
    return render(request, 'donation/dashboard_patient.html', {
        'requests': requests
    })

@login_required
def request_blood(request):
    profile = request.user.userprofile
    if profile.user_type != 'patient':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    if request.method == 'POST':
        form = BloodRequestForm(request.POST)
        if form.is_valid():
            blood_request = form.save(commit=False)
            blood_request.patient = request.user
            blood_request.hospital = profile.hospital
            blood_request.save()
            messages.success(request, 'Blood request submitted successfully!')
            return redirect('patient_dashboard')
    else:
        form = BloodRequestForm()
    
    return render(request, 'donation/request_blood.html', {'form': form})

@login_required
def my_requests(request):
    profile = request.user.userprofile
    if profile.user_type != 'patient':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    requests = BloodRequest.objects.filter(patient=request.user).order_by('-requested_date')
    return render(request, 'donation/my_requests.html', {'requests': requests})

@login_required
def donor_dashboard(request):
    profile = request.user.userprofile
    if profile.user_type != 'donor':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    donations = Donation.objects.filter(donor=request.user).order_by('-donation_date')
    return render(request, 'donation/dashboard_donor.html', {
        'donations': donations
    })

@login_required
def available_requests(request):
    profile = request.user.userprofile
    if profile.user_type != 'donor':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    # Show requests matching donor's blood group
    requests = BloodRequest.objects.filter(
        status='approved',
        blood_group=profile.blood_group
    ).exclude(
        donations__donor=request.user
    ).order_by('-requested_date')
    
    return render(request, 'donation/available_requests.html', {
        'requests': requests
    })

@login_required
def donate_blood(request, request_id):
    profile = request.user.userprofile
    if profile.user_type != 'donor':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    blood_request = get_object_or_404(BloodRequest, id=request_id, status='approved')
    
    if request.method == 'POST':
        form = DonationForm(request.POST)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = request.user
            donation.request = blood_request
            donation.save()
            messages.success(request, 'Thank you for your donation!')
            return redirect('donor_dashboard')
    else:
        form = DonationForm()
    
    return render(request, 'donation/donate_blood.html', {
        'blood_request': blood_request,
        'form': form
    })

@login_required
def my_donations(request):
    profile = request.user.userprofile
    if profile.user_type != 'donor':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    donations = Donation.objects.filter(donor=request.user).order_by('-donation_date')
    return render(request, 'donation/my_donations.html', {'donations': donations})

@login_required
def hospital_dashboard(request):
    profile = request.user.userprofile
    if profile.user_type != 'hospital':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    # Get requests for this hospital
    requests = BloodRequest.objects.filter(
        hospital=profile.hospital
    ).order_by('-requested_date')
    
    return render(request, 'donation/dashboard_hospital.html', {
        'requests': requests
    })

@login_required
def verify_requests(request):
    profile = request.user.userprofile
    if profile.user_type != 'hospital':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    # Get pending requests for this hospital
    requests = BloodRequest.objects.filter(
        hospital=profile.hospital,
        status='pending'
    ).order_by('required_date')
    
    return render(request, 'donation/verify_requests.html', {
        'requests': requests
    })

@login_required
def verify_request_action(request, request_id, action):
    profile = request.user.userprofile
    if profile.user_type != 'hospital':
        messages.error(request, 'Access denied')
        return redirect('home')
    
    blood_request = get_object_or_404(BloodRequest, id=request_id, hospital=profile.hospital)
    
    if action == 'approve':
        blood_request.status = 'approved'
        blood_request.verified_by = request.user
        messages.success(request, 'Request approved successfully!')
    elif action == 'reject':
        blood_request.status = 'rejected'
        blood_request.verified_by = request.user
        messages.success(request, 'Request rejected!')
    
    blood_request.save()
    return redirect('verify_requests')