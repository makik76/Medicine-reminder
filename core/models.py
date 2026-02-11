from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class UserProfile(models.Model):
    """Extended user profile with additional medical information"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    medical_conditions = models.TextField(blank=True, null=True, help_text="List any medical conditions")
    emergency_contact = models.CharField(max_length=15, blank=True, null=True)
    email_notifications = models.BooleanField(default=True)
    whatsapp_notifications = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}'s Profile"
    
    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"


class Medicine(models.Model):
    """Medicine catalog with detailed information"""
    MEDICINE_TYPES = [
        ('tablet', 'Tablet'),
        ('capsule', 'Capsule'),
        ('syrup', 'Syrup'),
        ('injection', 'Injection'),
        ('drops', 'Drops'),
        ('inhaler', 'Inhaler'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='medicines')
    name = models.CharField(max_length=200)
    medicine_type = models.CharField(max_length=20, choices=MEDICINE_TYPES, default='tablet')
    dosage = models.CharField(max_length=100, help_text="e.g., 100mg, 5ml")
    instructions = models.TextField(help_text="How to take the medicine")
    purpose = models.CharField(max_length=200, help_text="What is this medicine for?")
    side_effects = models.TextField(blank=True, null=True)
    prescribing_doctor = models.CharField(max_length=200, blank=True, null=True)
    prescription_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.dosage}"
    
    class Meta:
        verbose_name = "Medicine"
        verbose_name_plural = "Medicines"
        ordering = ['-created_at']


class Reminder(models.Model):
    """Medicine reminders with scheduling"""
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('custom', 'Custom'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('taken', 'Taken'),
        ('skipped', 'Skipped'),
        ('missed', 'Missed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reminders')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name='reminders')
    reminder_time = models.TimeField()
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default='daily')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    notify_by_email = models.BooleanField(default=True)
    notify_by_whatsapp = models.BooleanField(default=False)
    next_reminder = models.DateTimeField()
    last_notified = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.medicine.name} at {self.reminder_time.strftime('%I:%M %p')}"
    
    class Meta:
        verbose_name = "Reminder"
        verbose_name_plural = "Reminders"
        ordering = ['reminder_time']


class MedicineLog(models.Model):
    """Track when users take their medicines"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='medicine_logs')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name='logs')
    reminder = models.ForeignKey(Reminder, on_delete=models.SET_NULL, null=True, blank=True)
    taken_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=[
        ('taken', 'Taken'),
        ('skipped', 'Skipped'),
        ('missed', 'Missed'),
    ], default='taken')
    notes = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.medicine.name} - {self.taken_at.strftime('%Y-%m-%d %I:%M %p')}"
    
    class Meta:
        verbose_name = "Medicine Log"
        verbose_name_plural = "Medicine Logs"
        ordering = ['-taken_at']


class Pharmacy(models.Model):
    """Pharmacy directory with location and contact information"""
    name = models.CharField(max_length=200)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=10)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    is_24_hours = models.BooleanField(default=False)
    opening_hours = models.CharField(max_length=200, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.city}"
    
    class Meta:
        verbose_name = "Pharmacy"
        verbose_name_plural = "Pharmacies"
        ordering = ['name']


class Stock(models.Model):
    """Medicine availability and pricing at pharmacies"""
    pharmacy = models.ForeignKey(Pharmacy, on_delete=models.CASCADE, related_name='stock')
    medicine_name = models.CharField(max_length=200, help_text="Searchable medicine name")
    dosage = models.CharField(max_length=100, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)
    quantity = models.PositiveIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.medicine_name} at {self.pharmacy.name}"

    class Meta:
        verbose_name = "Medicine Stock"
        verbose_name_plural = "Medicine Stocks"
        unique_together = ('pharmacy', 'medicine_name', 'dosage')
