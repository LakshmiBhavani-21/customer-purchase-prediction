import os
import django
import sys

# Set up Django environment
sys.path.append(r'c:\Users\anjal\OneDrive\Desktop\MAIN PROJECT\customerpurchasing')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'customerpurchasing.settings')
django.setup()

from users.models import UserRegistrationModel

def check_users():
    users = UserRegistrationModel.objects.all()
    print(f"Total users: {users.count()}")
    for u in users:
        print(f"ID: {u.id}, Name: {u.name}, Status: {u.status}")

if __name__ == '__main__':
    check_users()
