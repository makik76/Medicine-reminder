from django.db import models
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta

from core.forms import UserRegistrationForm, UserLoginForm, MedicineForm, ReminderForm, UserProfileForm
from core.models import Medicine, Reminder, MedicineLog, Pharmacy, UserProfile, Stock


def home_view(request):
    """Landing page with features and information"""
    return render(request, 'home.html')


def demo_view(request):
    """Interactive demo page"""
    return render(request, 'demo.html')


def how_it_works_view(request):
    """How It Works page with detailed guide"""
    return render(request, 'how_it_works.html')


def signup_view(request):
    """User registration with validation and error handling"""
    if request.user.is_authenticated:
        return redirect('room')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Log the user in automatically after registration
            # Specify the backend since we have multiple ones configured
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Welcome {user.get_full_name()}! Your account has been created successfully.')
            return redirect('room')
        else:
            # Display form errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field.capitalize()}: {error}')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'signup.html', {'form': form})


def login_view(request):
    """User login with authentication"""
    if request.user.is_authenticated:
        return redirect('room')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user:
                login(request, user)
                messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
                next_page = request.GET.get('next', 'room')
                return redirect(next_page)
        else:
            # Better feedback: if the form is invalid, it usually means credentials failed
            messages.error(request, 'Invalid username or password. Please try again.')

    else:
        form = UserLoginForm()
    
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required(login_url='login')
def room_view(request):
    """Medicine reminders dashboard - Protected view with interaction handling"""
    if request.method == 'POST':
        reminder_id = request.POST.get('reminder_id')
        action = request.POST.get('action') # 'taken' or 'skip'
        reminder = get_object_or_404(Reminder, id=reminder_id, user=request.user)
        
        if action == 'taken':
            reminder.status = 'taken'
            # Schedule next occurrence
            if reminder.frequency == 'daily':
                reminder.next_reminder += timedelta(days=1)
            elif reminder.frequency == 'weekly':
                reminder.next_reminder += timedelta(weeks=1)
            elif reminder.frequency == 'monthly':
                # Simple month addition
                reminder.next_reminder += timedelta(days=30)
            
            # Reset status for next occurrence
            reminder.status = 'pending'
            reminder.save()
            # Log the action
            MedicineLog.objects.create(
                user=request.user,
                medicine=reminder.medicine,
                reminder=reminder,
                status='taken'
            )
            messages.success(request, f'Great job! You took your {reminder.medicine.name}.')
        elif action == 'skip':
            reminder.status = 'missed'
            reminder.save()
            MedicineLog.objects.create(
                user=request.user,
                medicine=reminder.medicine,
                reminder=reminder,
                status='skipped'
            )
            messages.info(request, f'You skipped {reminder.medicine.name}.')
            
        return redirect('room')

    # Get user's medicines
    medicines = Medicine.objects.filter(user=request.user, is_active=True)
    
    # Get today's reminders
    today_reminders = Reminder.objects.filter(
        user=request.user,
        is_active=True
    ).select_related('medicine').order_by('reminder_time')
    
    # Calculate adherence statistics
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    
    total_logs = MedicineLog.objects.filter(
        user=request.user,
        taken_at__date__gte=week_ago
    ).count()
    
    taken_logs = MedicineLog.objects.filter(
        user=request.user,
        taken_at__date__gte=week_ago,
        status='taken'
    ).count()
    
    adherence_rate = round((taken_logs / total_logs * 100) if total_logs > 0 else 0, 0)
    
    # Get recent pharmacy locations (search handling)
    search_query = request.GET.get('pharmacy_search', '')
    if search_query:
        # Search by pharmacy name/location OR medicine stock
        from core.models import Stock
        stock_matches = Stock.objects.filter(medicine_name__icontains=search_query, is_available=True)
        pharmacy_ids = stock_matches.values_list('pharmacy_id', flat=True)
        
        pharmacies = Pharmacy.objects.filter(
            models.Q(name__icontains=search_query) | 
            models.Q(city__icontains=search_query) |
            models.Q(address__icontains=search_query) |
            models.Q(id__in=pharmacy_ids),
            is_active=True
        ).distinct()
    else:
        pharmacies = Pharmacy.objects.filter(is_active=True)[:3]
    
    # Get profile for notification links
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    context = {
        'today': timezone.now(),
        'medicines': medicines,
        'reminders': today_reminders,
        'adherence_rate': int(adherence_rate),
        'taken_logs': taken_logs,
        'total_logs': total_logs,
        'active_prescriptions': medicines.count(),
        'upcoming_today': today_reminders.filter(status='pending').count(),
        'pharmacies': pharmacies,
        'profile': profile,
    }
    
    return render(request, 'room.html', context)


@login_required(login_url='login')
def add_medicine_view(request):
    """Add new medicine"""
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            medicine = form.save(commit=False)
            medicine.user = request.user
            medicine.save()
            messages.success(request, f'{medicine.name} has been added successfully!')
            return redirect('room')
    else:
        form = MedicineForm()
    
    return render(request, 'add_medicine.html', {'form': form})


@login_required(login_url='login')
def add_reminder_view(request):
    """Add new reminder"""
    if request.method == 'POST':
        form = ReminderForm(request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.user = request.user
            
            # If a medicine name was typed instead of selected
            if not reminder.medicine:
                medicine_name = form.cleaned_data.get('medicine_name')
                dosage = form.cleaned_data.get('dosage')
                
                # Check if this medicine already exists for the user
                medicine, created = Medicine.objects.get_or_create(
                    user=request.user,
                    name=medicine_name,
                    defaults={'dosage': dosage, 'instructions': 'Follow doctor\'s orders', 'purpose': 'Self-added reminder'}
                )
                reminder.medicine = medicine

            # Set next reminder time correctly
            reminder_time = form.cleaned_data['reminder_time']
            now = timezone.localtime(timezone.now())
            today = now.date()
            
            next_occurrence = timezone.make_aware(
                datetime.combine(today, reminder_time)
            )
            
            # If the time has already passed today, set it for tomorrow
            if next_occurrence <= now:
                next_occurrence += timedelta(days=1)
                
            reminder.next_reminder = next_occurrence
            reminder.save()
            messages.success(request, 'Reminder has been set successfully!')
            return redirect('room')
    else:
        form = ReminderForm()
        # Filter medicines to show only user's medicines
        form.fields['medicine'].queryset = Medicine.objects.filter(
            user=request.user, 
            is_active=True
        )
    
    return render(request, 'add_reminder.html', {'form': form})


def pricing_view(request):
    """Pricing page"""
    return render(request, 'pricing.html')


@login_required(login_url='login')
def medicine_detail_view(request, medicine_id):
    """Medicine detail page with animations, supporting both DB and demo data"""
    # Check if ID is numeric (real DB entry) or string (demo/landing page)
    if str(medicine_id).isdigit():
        medicine_obj = get_object_or_404(Medicine, id=medicine_id, user=request.user)
        # Convert DB object to display dictionary
        medicine = {
            'name': medicine_obj.name,
            'dosage': medicine_obj.dosage,
            'time': medicine_obj.reminder_set.first().reminder_time.strftime('%I:%M %p') if medicine_obj.reminder_set.exists() else 'N/A',
            'instructions': medicine_obj.instructions,
            'purpose': medicine_obj.purpose,
            'side_effects': medicine_obj.side_effects,
            'doctor': medicine_obj.prescribing_doctor,
            'frequency': medicine_obj.reminder_set.first().get_frequency_display() if medicine_obj.reminder_set.exists() else 'Daily',
            'icon': '💊',
            'color_start': '#667eea',
            'color_end': '#764ba2'
        }
    else:
        # Fallback to demo data for landing page explorations
        medicines_demo = {
            'aspirin': {
                'name': 'Aspirin 100mg',
                'dosage': '1 tablet',
                'time': '9:00 AM',
                'instructions': 'Take with food and plenty of water. Do not take on an empty stomach.',
                'purpose': 'Blood pressure control and cardiovascular health',
                'side_effects': 'May cause stomach upset, nausea, or heartburn. Contact your doctor if symptoms persist.',
                'doctor': 'Dr. Sarah Johnson',
                'frequency': 'Daily',
                'icon': '💊',
                'color_start': '#f093fb',
                'color_end': '#f5576c'
            },
            'insulin': {
                'name': 'Insulin Shot',
                'dosage': '10 units',
                'time': '2:00 PM',
                'instructions': 'Inject subcutaneously before your main meal. Rotate injection sites.',
                'purpose': 'Diabetes management and blood sugar control',
                'side_effects': 'May cause low blood sugar, injection site reactions. Monitor blood glucose regularly.',
                'doctor': 'Dr. Michael Chen',
                'frequency': 'Daily',
                'icon': '💉',
                'color_start': '#4facfe',
                'color_end': '#00f2fe'
            },
            'vitamin': {
                'name': 'Vitamin D3',
                'dosage': '1 capsule',
                'time': '8:00 PM',
                'instructions': 'Take after dinner with a full glass of water.',
                'purpose': 'Bone health, immunity support, and overall wellness',
                'side_effects': 'Generally well tolerated. Rare cases of nausea or constipation.',
                'doctor': 'Dr. Emily Rodriguez',
                'frequency': 'Daily',
                'icon': '💊',
                'color_start': '#fa709a',
                'color_end': '#fee140'
            }
        }
        medicine = medicines_demo.get(medicine_id, medicines_demo['aspirin'])
    
    return render(request, 'medicine_detail.html', {'medicine': medicine})


@login_required(login_url='login')
def check_reminders(request):
    """API endpoint to check for due reminders in real-time and trigger notifications"""
    local_now = timezone.localtime(timezone.now())
    # Check for reminders due in the last 5 minutes that are still pending
    five_minutes_ago = local_now - timedelta(minutes=5)
    
    due_reminders = Reminder.objects.filter(
        user=request.user,
        is_active=True,
        status='pending',
        reminder_time__lte=local_now.time(),
        # We also check next_reminder if it's set for today
        next_reminder__lte=local_now,
        next_reminder__gte=five_minutes_ago
    ).select_related('medicine')
    
    data = []
    for r in due_reminders:
        # Trigger notifications if not recently notified
        # We check if last_notified is more than 5 minutes ago or None
        if not r.last_notified or r.last_notified < five_minutes_ago:
            # Send Email Notification
            if r.notify_by_email:
                from core.notifications import send_medicine_email
                send_medicine_email(r)
            
            # Generate WhatsApp Link (frontend will handle the prompt/button usually, 
            # but we update last_notified anyway because the visual alarm is triggered)
            r.last_notified = local_now
            r.save(update_fields=['last_notified'])
            
        whatsapp_url = None
        if r.notify_by_whatsapp:
            from core.notifications import generate_whatsapp_link
            whatsapp_url = generate_whatsapp_link(r)

        data.append({
            'id': r.id,
            'medicine_name': r.medicine.name,
            'dosage': r.medicine.dosage,
            'time': r.reminder_time.strftime('%I:%M %p'),
            'type': r.medicine.get_medicine_type_display(),
            'whatsapp_url': whatsapp_url
        })
    
    return JsonResponse({'reminders': data})


def contact_view(request):
    """Contact page with form handling"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # Here you would typically send an email or save to database
        # For now, just show a success message
        messages.success(request, f'Thank you {name}! Your message has been sent. We\'ll get back to you soon.')
        return redirect('contact')
    
    return render(request, 'contact.html')

@login_required(login_url='login')
def profile_view(request):
    """User profile management view"""
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=user_profile)
        if form.is_valid():
            form.save()
            # Also update User model fields if provided in a separate form if needed
            # For simplicity, we just save the profile
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=user_profile)
    
    return render(request, 'profile.html', {'form': form, 'profile': user_profile})


@login_required(login_url='login')
def settings_view(request):
    """User preferences and settings view"""
    profile = request.user.profile
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Settings updated successfully!')
            return redirect('settings')
    else:
        form = UserProfileForm(instance=profile)
    
    return render(request, 'settings.html', {'form': form})


def medicine_search_view(request):
    """Search for medicine availability in pharmacies"""
    query = request.GET.get('q', '')
    results = []
    if query:
        from core.models import Stock
        results = Stock.objects.filter(
            medicine_name__icontains=query,
            is_available=True
        ).select_related('pharmacy').order_by('price')
        
    return render(request, 'search_results.html', {
        'query': query,
        'results': results
    })

import os
import json
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

# Load .env file for API keys
from pathlib import Path
from dotenv import load_dotenv
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(env_path)

@csrf_exempt
def chat_api(request):
    """Handle chat requests using Google Gemini API with rich context and health assistant persona"""
    if request.method == 'POST':
        try:
            import google.generativeai as genai
            import traceback
            from django.conf import settings
            
            data = json.loads(request.body)
            user_message = data.get('message', '')
            
            # Configure Gemini API - Load from .env
            api_key = os.environ.get('GEMINI_API_KEY', '').strip()
            
            # Check if API key is missing or still placeholder
            if not api_key or api_key == 'YOUR_API_KEY_HERE':
                print("DEBUG: GEMINI_API_KEY is missing or empty in .env")
                return JsonResponse({
                    'response': "🔑 **API Key Required!**\n\nTo activate me, please:\n\n1. Visit [Google AI Studio](https://aistudio.google.com/)\n2. Get your FREE API key\n3. Add it to the `.env` file\n4. Restart the server\n\nI'll be ready to help you then! 🚀"
                }, status=200)
            
            genai.configure(api_key=api_key)
            
            # --- CONTEXT GATHERING (The "Pro" Brain) ---
            user_context = ""
            if request.user.is_authenticated:
                user = request.user
                
                # 1. User Profile
                try:
                    profile = user.profile
                    profile_info = f"Age: {profile.age if profile.age else 'Unknown'}, Blood Type: {profile.blood_type}, Allergies: {profile.allergies}"
                except:
                    profile_info = "Profile not set up."

                # 2. Active Medicines
                medicines = Medicine.objects.filter(user=user, is_active=True)
                med_list = []
                for m in medicines:
                    med_list.append(f"- {m.name} ({m.dosage}): {m.purpose} (Instructions: {m.instructions})")
                med_str = "\n".join(med_list) if med_list else "No active medications recorded."

                # 3. Upcoming Reminders (Next 24 hours)
                now = timezone.now()
                tomorrow = now + timedelta(days=1)
                reminders = Reminder.objects.filter(
                    user=user, 
                    is_active=True, 
                    next_reminder__range=(now, tomorrow)
                ).order_by('next_reminder')
                
                rem_list = []
                for r in reminders:
                    local_time = timezone.localtime(r.next_reminder).strftime('%I:%M %p')
                    rem_list.append(f"- {r.medicine.name} at {local_time}")
                rem_str = "\n".join(rem_list) if rem_list else "No reminders for the next 24 hours."

                user_context = (
                    f"\n\n--- USER HEALTH CONTEXT (PRIVILEGED INFO) ---\n"
                    f"User: {user.first_name or user.username}\n"
                    f"Profile: {profile_info}\n"
                    f"Current Medications:\n{med_str}\n"
                    f"Upcoming Reminders:\n{rem_str}\n"
                    f"--------------------------------------------\n"
                    "INSTRUCTIONS: Use this context to give specific, personalized advice. "
                    "If the user asks about their meds, refer to the list above. "
                    "If they ask 'what's next?', verify with the reminders list."
                )

            # Initialize or retrieve chat history from session
            session_history = request.session.get('chat_history', [])
            
            # Convert session history to Gemini format
            formatted_history = []
            last_role = None
            for msg in session_history[-10:]:
                role = 'user' if msg['role'] == 'user' else 'model'
                if role != last_role:
                    if len(formatted_history) == 0 and role != 'user':
                        continue 
                    formatted_history.append({
                        'role': role,
                        'parts': [msg['content']]
                    })
                    last_role = role
            
            model = genai.GenerativeModel(
                model_name='gemini-1.5-flash',
                system_instruction=(
                    "You are the 'MediCare+ Advanced Health Assistant'.\n"
                    "Your Goal: Provide empathetic, accurate, and personalized health support.\n"
                    "Traits: Professional, Warm, Encouraging, Observant.\n"
                    f"{user_context}\n"
                    "GUIDELINES:\n"
                    "1. Safety First: Always include a disclaimer for medical symptoms: 'I am an AI, please consult a doctor.'\n"
                    "2. Be Concise: Keep answers under 4 sentences unless asked for a detailed explanation.\n"
                    "3. Be Interactive: If you see empty lists (no meds), encourage the user to add them to 'track their health effectively'.\n"
                )
            )
            
            try:
                chat = model.start_chat(history=formatted_history)
                response = chat.send_message(user_message)
                bot_text = response.text
            except Exception as inner_e:
                print(f"DEBUG: Chat Session Failed, trying single message. Error: {inner_e}")
                response = model.generate_content(user_message)
                bot_text = response.text
            
            # Update session
            session_history.append({'role': 'user', 'content': user_message})
            session_history.append({'role': 'bot', 'content': bot_text})
            request.session['chat_history'] = session_history[-20:]
            request.session.modified = True
            
            return JsonResponse({'response': bot_text})
            
        except Exception as e:
            traceback.print_exc()
            print(f"CRITICAL: Chat API failure: {e}")
            return JsonResponse({'response': (
                "I'm currently updating my internal systems. Please ensure your API key is valid and try again in a moment."
            )}, status=200)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@csrf_exempt
def deepseek_chat_api(request):
    """Handle chat requests using DeepSeek API with health assistant persona"""
    if request.method == 'POST':
        try:
            from openai import OpenAI
            import traceback
            
            data = json.loads(request.body)
            user_message = data.get('message', '')
            
            # Configure DeepSeek API - Load from .env
            api_key = os.environ.get('DEEPSEEK_API_KEY', '').strip()
            
            # Check if API key is missing or still placeholder
            if not api_key or api_key == 'your_deepseek_api_key_here':
                return JsonResponse({
                    'response': "🔑 **DeepSeek API Key Required!**\n\nTo activate me, please:\n\n1. Visit [DeepSeek Platform](https://platform.deepseek.com/)\n2. Get your API key\n3. Add it to the `.env` file as `DEEPSEEK_API_KEY`\n4. Restart the server\n\nI'll be ready to help you then! 🚀"
                }, status=200)
            
            # Initialize DeepSeek client (OpenAI-compatible)
            client = OpenAI(
                api_key=api_key,
                base_url="https://api.deepseek.com"
            )
            
            # --- CONTEXT GATHERING ---
            user_context = ""
            if request.user.is_authenticated:
                user = request.user
                
                # 1. User Profile
                try:
                    profile = user.profile
                    profile_info = f"Age: {profile.age if profile.age else 'Unknown'}, Blood Type: {profile.blood_type}, Allergies: {profile.allergies}"
                except:
                    profile_info = "Profile not set up."

                # 2. Active Medicines
                medicines = Medicine.objects.filter(user=user, is_active=True)
                med_list = []
                for m in medicines:
                    med_list.append(f"- {m.name} ({m.dosage}): {m.purpose} (Instructions: {m.instructions})")
                med_str = "\n".join(med_list) if med_list else "No active medications recorded."

                # 3. Upcoming Reminders (Next 24 hours)
                now = timezone.now()
                tomorrow = now + timedelta(days=1)
                reminders = Reminder.objects.filter(
                    user=user, 
                    is_active=True, 
                    next_reminder__range=(now, tomorrow)
                ).order_by('next_reminder')
                
                rem_list = []
                for r in reminders:
                    local_time = timezone.localtime(r.next_reminder).strftime('%I:%M %p')
                    rem_list.append(f"- {r.medicine.name} at {local_time}")
                rem_str = "\n".join(rem_list) if rem_list else "No reminders for the next 24 hours."

                user_context = (
                    f"\n\n--- USER HEALTH CONTEXT (PRIVILEGED INFO) ---\n"
                    f"User: {user.first_name or user.username}\n"
                    f"Profile: {profile_info}\n"
                    f"Current Medications:\n{med_str}\n"
                    f"Upcoming Reminders:\n{rem_str}\n"
                    f"--------------------------------------------\n"
                    "INSTRUCTIONS: Use this context to give specific, personalized advice. "
                    "If the user asks about their meds, refer to the list above. "
                    "If they ask 'what's next?', verify with the reminders list."
                )

            # Build system prompt
            system_prompt = (
                "You are the 'MediCare+ Advanced Health Assistant'.\n"
                "Your Goal: Provide empathetic, accurate, and personalized health support.\n"
                "Traits: Professional, Warm, Encouraging, Observant.\n"
                f"{user_context}\n"
                "GUIDELINES:\n"
                "1. Safety First: Always include a disclaimer for medical symptoms: 'I am an AI, please consult a doctor.'\n"
                "2. Be Concise: Keep answers under 4 sentences unless asked for a detailed explanation.\n"
                "3. Be Interactive: If you see empty lists (no meds), encourage the user to add them to 'track their health effectively'.\n"
            )

            # Get chat history from session
            session_history = request.session.get('deepseek_chat_history', [])
            
            # Build messages for DeepSeek
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add history (last 10 messages)
            for msg in session_history[-10:]:
                messages.append({
                    "role": msg['role'],
                    "content": msg['content']
                })
            
            # Add current user message
            messages.append({"role": "user", "content": user_message})
            
            # Call DeepSeek API
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                stream=False
            )
            
            bot_text = response.choices[0].message.content
            
            # Update session history
            session_history.append({'role': 'user', 'content': user_message})
            session_history.append({'role': 'assistant', 'content': bot_text})
            request.session['deepseek_chat_history'] = session_history[-20:]
            request.session.modified = True
            
            return JsonResponse({'response': bot_text})
            
        except Exception as e:
            traceback.print_exc()
            print(f"CRITICAL: DeepSeek Chat API failure: {e}")
            return JsonResponse({'response': (
                "I'm currently experiencing connection issues. Please ensure your DeepSeek API key is valid and try again."
            )}, status=200)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)
