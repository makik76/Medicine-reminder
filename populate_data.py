import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'srsproject.settings')
django.setup()

from core.models import Pharmacy, Stock, Medicine

def populate_samples():
    # Create some pharmacies if none exist
    if not Pharmacy.objects.exists():
        Pharmacy.objects.create(name="City Central Pharmacy", address="123 Health St", city="Karachi", phone="+923001234567")
        Pharmacy.objects.create(name="Lifeline Medicos", address="456 Wellness Rd", city="Lahore", phone="+923007654321")
        Pharmacy.objects.create(name="MediQuick Pro", address="789 Safety Ave", city="Karachi", phone="+923019876543")

    pharmacies = Pharmacy.objects.all()
    medicines = ["Aspirin 100mg", "Insulin", "Panadol", "Metformin", "Amoxicillin", "Vitamin D3"]

    for pharm in pharmacies:
        for med in medicines:
            # Random price between 5 and 50
            price = round(random.uniform(5.0, 50.0), 2)
            Stock.objects.get_or_create(
                pharmacy=pharm,
                medicine_name=med,
                defaults={'price': price, 'is_available': True, 'quantity': 50}
            )

if __name__ == "__main__":
    populate_samples()
    print("Sample data populated!")
