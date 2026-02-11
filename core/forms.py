from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import UserProfile, Medicine, Reminder

class UserRegistrationForm(UserCreationForm):
    """Enhanced user registration form with additional fields"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email'
        })
    )
    first_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First Name'
        })
    )
    last_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last Name'
        })
    )
    phone = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Phone Number'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Choose a username'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Create a password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            # Create user profile
            UserProfile.objects.create(
                user=user,
                phone=self.cleaned_data.get('phone', '')
            )
        return user


class UserProfileForm(forms.ModelForm):
    """Form for updating user profile and health information"""
    class Meta:
        model = UserProfile
        fields = ['phone', 'date_of_birth', 'medical_conditions', 'emergency_contact', 'email_notifications', 'whatsapp_notifications']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'medical_conditions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Any chronic conditions...'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Emergency Contact Number'}),
            'email_notifications': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'whatsapp_notifications': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class UserLoginForm(AuthenticationForm):
    """Custom login form with styled widgets"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or Email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )


class MedicineForm(forms.ModelForm):
    """Form for adding and editing medicines"""
    class Meta:
        model = Medicine
        fields = ['name', 'medicine_type', 'dosage', 'instructions', 'purpose', 
                  'side_effects', 'prescribing_doctor', 'prescription_date']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Medicine Name'
            }),
            'medicine_type': forms.Select(attrs={'class': 'form-control'}),
            'dosage': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 100mg, 5ml'
            }),
            'instructions': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'How to take this medicine',
                'rows': 3
            }),
            'purpose': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'What is this medicine for?'
            }),
            'side_effects': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Any known side effects (optional)',
                'rows': 2
            }),
            'prescribing_doctor': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Doctor\'s name (optional)'
            }),
            'prescription_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }


class ReminderForm(forms.ModelForm):
    """Form for creating medicine reminders"""
    medicine_name = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Or type medicine name here...'
        })
    )
    dosage = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Dosage (e.g., 100mg)'
        })
    )

    class Meta:
        model = Reminder
        fields = ['medicine', 'medicine_name', 'dosage', 'reminder_time', 'frequency', 'notes', 'notify_by_email', 'notify_by_whatsapp']
        widgets = {
            'medicine': forms.Select(attrs={'class': 'form-control'}),
            'reminder_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'frequency': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Additional notes (optional)',
                'rows': 2
            }),
            'notify_by_email': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notify_by_whatsapp': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['medicine'].required = False

    def clean(self):
        cleaned_data = super().clean()
        medicine = cleaned_data.get('medicine')
        medicine_name = cleaned_data.get('medicine_name')

        if not medicine and not medicine_name:
            raise forms.ValidationError("Please select a medicine or enter a medicine name.")
        
        return cleaned_data
