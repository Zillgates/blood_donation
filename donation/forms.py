from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile, Hospital, BloodRequest, Donation

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    phone = forms.CharField(max_length=15, required=True)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=True)
    user_type = forms.ChoiceField(choices=UserProfile.USER_TYPES, required=True)
    blood_group = forms.ChoiceField(choices=UserProfile.BLOOD_GROUPS, required=False)
    hospital = forms.ModelChoiceField(queryset=Hospital.objects.all(), required=False)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            profile = user.userprofile
            profile.phone = self.cleaned_data['phone']
            profile.address = self.cleaned_data['address']
            profile.user_type = self.cleaned_data['user_type']
            profile.blood_group = self.cleaned_data['blood_group']
            if self.cleaned_data['hospital']:
                profile.hospital = self.cleaned_data['hospital']
            profile.save()
        return user

class BloodRequestForm(forms.ModelForm):
    required_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = BloodRequest
        fields = ['blood_group', 'units_required', 'urgency', 'reason', 'required_date']
        widgets = {
            'reason': forms.Textarea(attrs={'rows': 4}),
        }

class DonationForm(forms.ModelForm):
    class Meta:
        model = Donation
        fields = ['units_donated']