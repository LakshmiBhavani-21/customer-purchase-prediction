# Create your views here.
from django.shortcuts import render,redirect
from django.contrib import messages
from users.models import UserRegistrationModel, Product


# Create your views here.
def AdminLoginCheck(request):
    if request.method == 'POST':
        usrid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')
        print("User ID is = ", usrid)
        if usrid == 'admin' and pswd == 'admin':
            return render(request, 'admins/AdminHome.html')

        else:
            messages.success(request, 'Please Check Your Login Details')
    return render(request, 'AdminLogin.html', {})



def RegisterUsersView(request):
    data = UserRegistrationModel.objects.all()
    return render(request, 'admins/viewregisterusers.html', context={'data': data})




def ActivaUsers(request):
    if request.method == 'GET':
        user_id = request.GET.get('uid')
        
        if user_id:  # Ensure user_id is not None
            status = 'activated'
            print("Activating user with ID =", user_id)
            UserRegistrationModel.objects.filter(id=user_id).update(status=status)

        # Redirect to the view where users are listed after activation
        return redirect('RegisterUsersView')  # Replace with your actual URL name

def DeleteUsers(request):
    if request.method == 'GET':
        user_id = request.GET.get('uid')
        
        if user_id:  # Ensure user_id is not None
            print("Deleting user with ID =", user_id)
            UserRegistrationModel.objects.filter(id=user_id).delete()

        # Redirect to the view where users are listed after deletion
        return redirect('RegisterUsersView')  # Replace with your actual URL name

def adminhome(request):
    return render(request, 'admins/AdminHome.html')

def add_product(request):
    if request.method == 'POST':
        try:
            name = request.POST.get('name')
            category = request.POST.get('category')
            price = request.POST.get('price')
            min_price = request.POST.get('min_price') or 0
            max_price = request.POST.get('max_price') or 1000
            rating = request.POST.get('rating') or 0.0
            default_time = request.POST.get('default_time') or 120
            description = request.POST.get('description')
            image = request.FILES.get('image')

            if not name or not category or not price:
                messages.error(request, 'Please fill in all required fields.')
                return render(request, 'admins/add_product.html')

            product = Product(
                name=name,
                category=category,
                price=price,
                min_price=min_price,
                max_price=max_price,
                rating=rating,
                default_time=default_time,
                description=description,
                image=image
            )
            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('adminhome')
        except Exception as e:
            print("Add Product Error:", str(e))
            messages.error(request, f'Error adding product: {str(e)}')
            return redirect('view_products')

    return render(request, 'admins/add_product.html')


def view_products(request):
    products = Product.objects.all()
    return render(request, 'admins/view_products.html', {'products': products})


def delete_product(request):
    product_id = request.GET.get('pid')
    if product_id:
        Product.objects.filter(id=product_id).delete()
        messages.success(request, 'Product deleted successfully!')
    return redirect('view_products')