import urllib.parse
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

def send_medicine_email(reminder):
    """
    Sends an email notification for a medicine reminder.
    """
    subject = f"Reminder: Time to take your {reminder.medicine.name}"
    message = (
        f"Hello {reminder.user.first_name or reminder.user.username},\n\n"
        f"This is a reminder to take your medication:\n\n"
        f"Medicine: {reminder.medicine.name}\n"
        f"Dosage: {reminder.medicine.dosage}\n"
        f"Time: {reminder.reminder_time.strftime('%I:%M %p')}\n\n"
        f"Instructions: {reminder.medicine.instructions}\n\n"
        f"Please log in to MediCare+ to mark this as taken.\n\n"
        f"Stay healthy!\n"
        f"The MediCare+ Team"
    )
    recipient_list = [reminder.user.email]
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            recipient_list,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def generate_whatsapp_link(reminder):
    """
    Generates a pre-filled WhatsApp link for a medicine reminder.
    """
    phone = reminder.user.profile.phone if hasattr(reminder.user, 'profile') else None
    if not phone:
        return None
        
    text = (
        f"Reminder: Time to take {reminder.medicine.name} ({reminder.medicine.dosage}). "
        f"Instructions: {reminder.medicine.instructions}"
    )
    encoded_text = urllib.parse.quote(text)
    
    # WhatsApp deep link format: https://wa.me/phonenumber/?text=urlencodedtext
    # Clean phone number (strip spaces, +, etc. - though wa.me takes digits)
    clean_phone = ''.join(filter(str.isdigit, phone))
    
    return f"https://wa.me/{clean_phone}/?text={encoded_text}"
