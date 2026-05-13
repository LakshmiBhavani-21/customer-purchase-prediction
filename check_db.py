import os
import django
import sys

# Set up Django environment
sys.path.append(r'c:\Users\anjal\OneDrive\Desktop\MAIN PROJECT\customerpurchasing')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'customerpurchasing.settings')
django.setup()

from users.models import Product

def check_db():
    products = Product.objects.all()
    print(f"Total products: {products.count()}")
    for p in products:
        print(f"ID: {p.id}, Name: {p.name[:30]}, Category: {p.category}, Image: {p.image}")

if __name__ == '__main__':
    check_db()
