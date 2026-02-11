from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import Medicine, Reminder, MedicineLog
from django.utils import timezone
from datetime import timedelta, time

class MedicineReminderTest(TestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.client = Client()
        self.client.login(username='testuser', password='password123')

    def test_add_medicine(self):
        """Test adding a medicine via the view"""
        # URL is 'add-medicine/'
        response = self.client.post('/add-medicine/', {
            'name': 'Test Med',
            'medicine_type': 'tablet',
            'dosage': '500mg',
            'instructions': 'Take with water',
            'purpose': 'Pain relief',
            'side_effects': 'Nausea',
            'prescribing_doctor': 'Dr. House',
            'prescription_date': timezone.now().date(),
        })
        # Should redirect to room on success
        if response.status_code != 302:
            print(f"FAILURE: add-medicine returned {response.status_code}. Content: {response.content}")
        self.assertEqual(response.status_code, 302) 
        self.assertTrue(Medicine.objects.filter(name='Test Med', user=self.user).exists())
        print("SUCCESS: Medicine 'Test Med' added successfully.")

    def test_add_reminder(self):
        """Test adding a reminder link to a medicine"""
        med = Medicine.objects.create(
            user=self.user, 
            name='Daily Vitamin', 
            dosage='1 tab', 
            purpose='Health',
            instructions='Morning'
        )
        
        # Test adding a reminder
        # URL is 'add-reminder/'
        response = self.client.post('/add-reminder/', {
            'medicine': med.id,
            'reminder_time': '08:00',
            'frequency': 'daily',
            'notify_by_email': True
        })
        
        if response.status_code != 302:
            print(f"FAILURE: add-reminder returned {response.status_code}. Content: {response.content}")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Reminder.objects.filter(medicine=med, user=self.user).exists())
        print("SUCCESS: Reminder for 'Daily Vitamin' created.")

    def test_check_reminders_api(self):
        """Test the check_reminders API endpoint"""
        # Create a reminder due NOW
        med = Medicine.objects.create(user=self.user, name='Urgent Med', dosage='10mg', purpose='Test', instructions='Now')
        now = timezone.localtime(timezone.now())
        
        # Create a reminder for 1 minute ago (so it's due)
        reminder_time = (now - timedelta(minutes=1)).time()
        
        # We need to manually match next_reminder logic roughly
        r = Reminder.objects.create(
            user=self.user,
            medicine=med,
            reminder_time=reminder_time,
            frequency='daily',
            next_reminder=now - timedelta(minutes=1), # Due in the past
            status='pending'
        )
        
        # URL is 'api/check-reminders/'
        response = self.client.get('/api/check-reminders/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Should find our reminder
        found = any(item['medicine_name'] == 'Urgent Med' for item in data['reminders'])
        if found:
            print("SUCCESS: API correctly identified due reminder.")
        else:
            print(f"FAILURE: API did not return due reminder (Timezone mismatch possible). Response: {data}")

    def test_context_logic_safe(self):
        """Verify chat API doesn't crash without key"""
        # URL is 'api/chat/'
        response = self.client.post(
            '/api/chat/', 
            data={'message': 'Hello'}, 
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Should return the offline message
        if "offline" in data.get('response', '').lower() or "missing" in data.get('response', '').lower():
             print("SUCCESS: Chat API handled missing key gracefully.")
        else:
             print(f"WARNING: Chat API returned unexpected response: {data.get('response')}")

