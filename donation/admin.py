from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, Hospital, BloodRequest, Donation
from django.utils.html import format_html

# Inline for UserProfile
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'User Profile'
    fk_name = 'user'
    fieldsets = (
        ('Personal Information', {
            'fields': ('user_type', 'phone', 'address', 'blood_group')
        }),
        ('Hospital Information', {
            'fields': ('hospital', 'is_verified'),
            'classes': ('collapse',)
        }),
    )

# Custom User Admin
class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_user_type', 'get_hospital', 'is_staff')
    list_filter = ('userprofile__user_type', 'userprofile__hospital', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'userprofile__phone')
    
    def get_user_type(self, obj):
        try:
            return obj.userprofile.get_user_type_display()
        except:
            return "Not Set"
    get_user_type.short_description = 'User Type'
    get_user_type.admin_order_field = 'userprofile__user_type'
    
    def get_hospital(self, obj):
        try:
            return obj.userprofile.hospital.name if obj.userprofile.hospital else "Not Set"
        except:
            return "Not Set"
    get_hospital.short_description = 'Hospital'
    get_hospital.admin_order_field = 'userprofile__hospital'
    
    def get_inline_instances(self, request, obj=None):
        if not obj:
            return list()
        return super().get_inline_instances(request, obj)

# Hospital Admin
@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact', 'get_patient_count', 'get_staff_count', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'address', 'contact')
    ordering = ('name',)
    
    def get_patient_count(self, obj):
        return obj.userprofile_set.filter(user_type='patient').count()
    get_patient_count.short_description = 'Patients'
    
    def get_staff_count(self, obj):
        return obj.userprofile_set.filter(user_type='hospital').count()
    get_staff_count.short_description = 'Staff'

# Blood Request Admin
@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient_name', 'hospital', 'blood_group', 'units_required', 
                   'urgency_badge', 'status_badge', 'requested_date', 'verified_by')
    list_filter = ('status', 'blood_group', 'urgency', 'hospital', 'requested_date')
    search_fields = ('patient__username', 'patient__first_name', 'patient__last_name', 
                    'hospital__name', 'reason')
    list_per_page = 25
    date_hierarchy = 'requested_date'
    actions = ['mark_as_approved', 'mark_as_rejected']
    
    fieldsets = (
        ('Patient Information', {
            'fields': ('patient', 'hospital')
        }),
        ('Blood Request Details', {
            'fields': ('blood_group', 'units_required', 'urgency', 'reason', 'required_date')
        }),
        ('Status Information', {
            'fields': ('status', 'verified_by', 'verified_date'),
            'classes': ('collapse',)
        }),
    )
    
    def patient_name(self, obj):
        return f"{obj.patient.get_full_name()} ({obj.patient.username})"
    patient_name.short_description = 'Patient'
    
    def urgency_badge(self, obj):
        color_map = {
            'low': 'info',
            'medium': 'warning',
            'high': 'orange',
            'critical': 'danger'
        }
        return format_html(
            '<span class="badge badge-{}">{}</span>',
            color_map.get(obj.urgency, 'secondary'),
            obj.get_urgency_display().upper()
        )
    urgency_badge.short_description = 'Urgency'
    
    def status_badge(self, obj):
        color_map = {
            'pending': 'warning',
            'approved': 'success',
            'rejected': 'danger',
            'fulfilled': 'info'
        }
        return format_html(
            '<span class="badge badge-{}">{}</span>',
            color_map.get(obj.status, 'secondary'),
            obj.get_status_display().upper()
        )
    status_badge.short_description = 'Status'
    
    def mark_as_approved(self, request, queryset):
        updated = queryset.update(status='approved')
        self.message_user(request, f'{updated} request(s) marked as approved.')
    mark_as_approved.short_description = "Mark selected requests as approved"
    
    def mark_as_rejected(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} request(s) marked as rejected.')
    mark_as_rejected.short_description = "Mark selected requests as rejected"

# Donation Admin
@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('id', 'donor_name', 'request_link', 'blood_group', 'units_donated', 
                   'donation_date', 'status_badge')
    list_filter = ('is_completed', 'donation_date', 'request__blood_group')
    search_fields = ('donor__username', 'donor__first_name', 'donor__last_name')
    list_per_page = 25
    date_hierarchy = 'donation_date'
    
    def donor_name(self, obj):
        return f"{obj.donor.get_full_name()} ({obj.donor.username})"
    donor_name.short_description = 'Donor'
    
    def blood_group(self, obj):
        return obj.request.blood_group
    blood_group.short_description = 'Blood Group'
    
    def request_link(self, obj):
        return format_html(
            '<a href="../bloodrequest/{}/change/">Request #{}</a>',
            obj.request.id,
            obj.request.id
        )
    request_link.short_description = 'Blood Request'
    
    def status_badge(self, obj):
        if obj.is_completed:
            return format_html('<span class="badge badge-success">Completed</span>')
        return format_html('<span class="badge badge-warning">Pending</span>')
    status_badge.short_description = 'Status'

# Unregister default User admin and register custom
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Custom Admin Site Title
admin.site.site_title = "LifeLink Blood Donation"
admin.site.site_header = "LifeLink Blood Donation Administration"
admin.site.index_title = "Welcome to LifeLink Blood Donation System"