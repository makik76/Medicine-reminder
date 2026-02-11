from django.contrib import admin
from .models import UserProfile, Medicine, Reminder, MedicineLog, Pharmacy

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin interface for User Profiles"""
    list_display = ['user', 'phone', 'date_of_birth', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__email', 'phone']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'phone', 'date_of_birth')
        }),
        ('Medical Information', {
            'fields': ('medical_conditions', 'emergency_contact')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    """Admin interface for Medicines"""
    list_display = ['name', 'user', 'medicine_type', 'dosage', 'is_active', 'created_at']
    list_filter = ['medicine_type', 'is_active', 'created_at']
    search_fields = ['name', 'user__username', 'purpose']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'name', 'medicine_type', 'dosage')
        }),
        ('Details', {
            'fields': ('instructions', 'purpose', 'side_effects')
        }),
        ('Prescription', {
            'fields': ('prescribing_doctor', 'prescription_date')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    """Admin interface for Reminders"""
    list_display = ['medicine', 'user', 'reminder_time', 'frequency', 'status', 'is_active']
    list_filter = ['frequency', 'status', 'is_active', 'created_at']
    search_fields = ['medicine__name', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Reminder Details', {
            'fields': ('user', 'medicine', 'reminder_time', 'frequency')
        }),
        ('Status', {
            'fields': ('status', 'is_active', 'next_reminder')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(MedicineLog)
class MedicineLogAdmin(admin.ModelAdmin):
    """Admin interface for Medicine Logs"""
    list_display = ['medicine', 'user', 'status', 'taken_at']
    list_filter = ['status', 'taken_at']
    search_fields = ['medicine__name', 'user__username']
    readonly_fields = ['taken_at']
    date_hierarchy = 'taken_at'
    
    fieldsets = (
        ('Log Details', {
            'fields': ('user', 'medicine', 'reminder', 'status', 'taken_at')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )


@admin.register(Pharmacy)
class PharmacyAdmin(admin.ModelAdmin):
    """Admin interface for Pharmacies"""
    list_display = ['name', 'city', 'state', 'phone', 'is_24_hours', 'is_active']
    list_filter = ['city', 'state', 'is_24_hours', 'is_active']
    search_fields = ['name', 'city', 'address', 'phone']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Pharmacy Information', {
            'fields': ('name', 'phone', 'email')
        }),
        ('Location', {
            'fields': ('address', 'city', 'state', 'zip_code', 'latitude', 'longitude')
        }),
        ('Operating Hours', {
            'fields': ('is_24_hours', 'opening_hours')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
