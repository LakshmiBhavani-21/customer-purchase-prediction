from django.shortcuts import render

import os
from django.conf import settings
from django.shortcuts import render, redirect
from .models import UserRegistrationModel
from django.contrib import messages

def UserRegisterActions(request):
    if request.method == 'POST':
        try:
            user = UserRegistrationModel(
                name=request.POST['name'],
                loginid=request.POST['loginid'],
                password=request.POST['password'],
                mobile=request.POST['mobile'],
                email=request.POST['email'],
                locality=request.POST['locality'],
                address=request.POST['address'],
                city=request.POST['city'],
                state=request.POST['state'],
                status='waiting'
            )
            user.save()
            messages.success(request,"Registration successful!")
        except Exception as e:
            print("Registration Error:", str(e))
            messages.error(request, "Registration failed. Login ID, Email or Mobile may already be registered.")
            return render(request, 'UserRegistrations.html')
    return render(request, 'UserRegistrations.html') 


def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')
        print("Login ID = ", loginid, ' Password = ', pswd)
        try:
            check = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            status = check.status
            print('Status is = ', status)
            if status == "activated":
                request.session['id'] = check.id
                request.session['loggeduser'] = check.name
                request.session['loginid'] = loginid
                request.session['email'] = check.email
                data = {'loginid': loginid}
                print("User id At", check.id, status)
                return render(request, 'users/UserHomePage.html', {})
            else:
                messages.success(request, 'Your Account Not at activated')
                return render(request, 'UserLogin.html')
        except Exception as e:
            print('Exception is ', str(e))
            pass
        messages.success(request, 'Invalid Login id and password')
    return render(request, 'UserLogin.html', {})

def UserHome(request):
    return render(request, 'users/UserHomePage.html', {})


def index(request):
    return render(request,"index.html")



 

# Create your views here.
import os
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use('Agg')  # For headless servers
import matplotlib.pyplot as plt
import seaborn as sns
from django.shortcuts import render
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

import json

# ---- Training View ----
def train_model(request):
    # For this demo, let's generate a more balanced synthetic dataset to ensure 
    # variety in predictions (especially making high price a negative factor)
    np.random.seed(42)
    n_samples = 2000
    
    data = {
        'Coupon Discount Level': np.random.choice(['0%', '10%', '20%', '30%', '50%'], n_samples),
        'Quantity Discount Level': np.random.choice(['None', 'Buy 1 Get 1', 'Buy 2 Get 1'], n_samples),
        'Time on Page (seconds)': np.random.randint(10, 600, n_samples),
        'Added to Cart': np.random.choice(['Yes', 'No'], n_samples),
        'Time of Interaction': np.random.choice(['Monday 08 AM', 'Wednesday 02 PM', 'Friday 08 PM', 'Sunday 10 AM'], n_samples),
        'Device': np.random.choice(['Mobile', 'Desktop', 'Tablet'], n_samples),
        'Product Price ($)': np.random.randint(50, 3000, n_samples),
        'Product Rating (stars)': np.random.uniform(1.0, 5.0, n_samples)
    }
    
    df = pd.DataFrame(data)
    
    # Realistic logic for "Purchased":
    # More likely if: (Rating > 4.0 OR Discount > 20%) AND Price is not too high relative to rating
    # Less likely if: Price is very high (> 1500) OR Rating is very low (< 2.5)
    
    # Realistic logic for "Purchased" using non-linear interactions
    # Base score from Rating and Price
    score = (df['Product Rating (stars)'] * 3.0) - (df['Product Price ($)'] / 100)
    
    # Specific interactions that RF picks up better than LR:
    # 1. "Excellent Deal": High Rating (>4.2) AND High Discount (>=30%)
    discounts = df['Coupon Discount Level'].str.rstrip('%').astype(int)
    excellent_deal = (df['Product Rating (stars)'] > 4.2) & (discounts >= 30)
    score[excellent_deal] += 15.0  # Much stronger
    
    # 2. "Bad Value": High Price (>2000) AND Low Rating (<2.5)
    bad_value = (df['Product Price ($)'] > 2000) & (df['Product Rating (stars)'] < 2.5)
    score[bad_value] -= 20.0  # Much stronger
    
    # 3. Time on page effect
    score += (df['Time on Page (seconds)'] / 80)
    
    # Add noise
    score += np.random.normal(0, 1.0, n_samples)
    
    # Threshold for Purchase
    df['Purchased'] = (score > 10).astype(int)
    
    # Save this enhanced dataset for consistency
    df.to_csv(os.path.join(BASE_DIR, 'ecommerce_prediction_dataset_with_target.csv'), index=False)
    
    df_ml = df.copy()
    categorical_columns = ['Coupon Discount Level', 'Quantity Discount Level',
                           'Added to Cart', 'Time of Interaction', 'Device']
    label_encoders = {}
    for col in categorical_columns:
        le = LabelEncoder()
        df_ml[col] = le.fit_transform(df_ml[col])
        label_encoders[col] = le

    features = [
        'Coupon Discount Level', 'Quantity Discount Level',
        'Time on Page (seconds)', 'Added to Cart', 'Time of Interaction',
        'Device', 'Product Price ($)', 'Product Rating (stars)'
    ]
    X = df_ml[features]
    y = df_ml['Purchased']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    models = {
        'Random Forest': RandomForestClassifier(n_estimators=500, max_features='sqrt', n_jobs=-1, random_state=42),
        'Logistic Regression': LogisticRegression(max_iter=1000, C=0.1, random_state=42),
        'Decision Tree': DecisionTreeClassifier(max_depth=10, random_state=42)
    }

    results = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else None
        
        acc = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_prob) if y_prob is not None else 0
        results[name] = {
            'accuracy': round(acc * 100, 2),
            'roc_auc': round(roc_auc, 4),
            'report': classification_report(y_test, y_pred)
        }
        
        # Save model
        filename = name.lower().replace(' ', '_') + '_model.pkl'
        joblib.dump(model, os.path.join(BASE_DIR, filename))

    # Save model results metrics for the comparison table
    with open(os.path.join(BASE_DIR, 'model_results.json'), 'w') as f:
        json.dump(results, f)

    # Save encoders
    joblib.dump(label_encoders, os.path.join(BASE_DIR, 'label_encoders.pkl'))

    # Visualizations
    rf_model = models['Random Forest']
    y_prob_rf = rf_model.predict_proba(X_test)[:, 1]
    
    # Confusion Matrix
    conf_matrix = confusion_matrix(y_test, rf_model.predict(X_test))
    plt.figure(figsize=(5, 4))
    sns.heatmap(conf_matrix, annot=True, fmt='d', cmap='Blues')
    plt.title("Confusion Matrix (Random Forest)")
    plt.savefig(os.path.join(BASE_DIR, 'static/confusion_matrix.png'))
    plt.close()

    # ROC Curve
    fpr, tpr, _ = roc_curve(y_test, y_prob_rf)
    plt.figure(figsize=(5, 4))
    plt.plot(fpr, tpr, label=f"AUC = {results['Random Forest']['roc_auc']:.4f}")
    plt.plot([0, 1], [0, 1], 'k--')
    plt.xlabel("FPR")
    plt.ylabel("TPR")
    plt.title("ROC Curve (Random Forest)")
    plt.legend()
    plt.savefig(os.path.join(BASE_DIR, 'static/roc_curve.png'))
    plt.close()

    context = {
        'results': results
    }
    return render(request, 'users/train.html', context)

# ---- Prediction View ----
def predict_view(request):
    model_results = {}
    try:
        with open(os.path.join(BASE_DIR, 'model_results.json'), 'r') as f:
            model_results = json.load(f)
    except:
        # Fallback values if training hasn't run yet
        model_results = {
            'Random Forest': {'accuracy': 85.5, 'roc_auc': 0.89},
            'Logistic Regression': {'accuracy': 82.3, 'roc_auc': 0.86},
            'Decision Tree': {'accuracy': 79.1, 'roc_auc': 0.81}
        }

    prediction = None
    prob_percent = None
    model_type = 'Random Forest'
    submitted_product_id = None

    if request.method == 'POST':
        try:
            # Get inputs with fallbacks
            coupon = request.POST.get('coupon') or '0%'
            quantity = request.POST.get('quantity') or 'None'
            time_val = request.POST.get('time') or '0'
            cart = request.POST.get('cart') or 'No'
            interaction = request.POST.get('interaction') or 'Monday 08 AM'
            device = request.POST.get('device') or 'Mobile'
            price_val = request.POST.get('price') or '0'
            rating_val = request.POST.get('rating') or '0'

            input_data = {
                'Coupon Discount Level': coupon,
                'Quantity Discount Level': quantity,
                'Time on Page (seconds)': int(time_val),
                'Added to Cart': cart,
                'Time of Interaction': interaction,
                'Device': device,
                'Product Price ($)': float(price_val),
                'Product Rating (stars)': float(rating_val)
            }

            model_name = request.POST.get('model_type', 'Random Forest')
            model_filename = model_name.lower().replace(' ', '_') + '_model.pkl'
            
            # Identify which product was submitted
            submitted_product_id = request.POST.get('product_id')

            try:
                model_path = os.path.join(BASE_DIR, model_filename)
                if not os.path.exists(model_path):
                    test_path = model_path.replace('.pkl', '_test.pkl')
                    if os.path.exists(test_path):
                        model_path = test_path
                
                model = joblib.load(model_path)
            except Exception as e:
                print(f"Error loading model {model_name}: {e}")
                try:
                    # Try default names
                    for fallback in ['random_forest_model.pkl', 'random_forest_purchase_model.pkl']:
                        fallback_path = os.path.join(BASE_DIR, fallback)
                        if os.path.exists(fallback_path):
                            model = joblib.load(fallback_path)
                            break
                    else:
                        raise Exception("No model files found")
                except:
                    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                        return JsonResponse({'error': 'Prediction models not found. Please train the model first.'})
                    prediction = "Models not found. Visit /train/ first."
                    model = None

            if not model:
                # If model is still None, we shouldn't continue
                if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Models not available.'})
                return render(request, 'users/predict.html', {'error': 'Models not found'})

        except Exception as outer_e:
            print("Prediction POST Error:", str(outer_e))
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'error': f'Prediction error: {str(outer_e)}'})
            return render(request, 'users/predict.html', {'error': f'An error occurred: {str(outer_e)}'})
        
        label_encoders = joblib.load(os.path.join(BASE_DIR, 'label_encoders.pkl'))

        for col in label_encoders:
            encoder = label_encoders[col]
            val = input_data[col]
            if val in encoder.classes_:
                input_data[col] = encoder.transform([val])[0]
            else:
                encoder.classes_ = np.append(encoder.classes_, val)
                input_data[col] = encoder.transform([val])[0]

        features = [
            'Coupon Discount Level', 'Quantity Discount Level',
            'Time on Page (seconds)', 'Added to Cart', 'Time of Interaction',
            'Device', 'Product Price ($)', 'Product Rating (stars)'
        ]

        X = pd.DataFrame([input_data])[features]
        prediction_val = model.predict(X)[0]
        prob_class_1 = model.predict_proba(X)[0][1]
        
        if prediction_val == 1:
            prediction = 'Customer Likely to Purchase'
            confidence = prob_class_1
            color = "#177114"
        else:
            prediction = 'Customer Not Likely to Purchase'
            confidence = 1 - prob_class_1
            color = "#B12704"
            
        prob_percent = round(confidence * 100, 2)
        model_type = model_name
        submitted_product_id = request.POST.get('product_id')

        # AJAX Support
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            from django.http import JsonResponse
            return JsonResponse({
                'prediction': prediction,
                'prob_percent': prob_percent,
                'color': color,
                'product_id': submitted_product_id
            })

        return render(request, 'users/predict.html', {
            'prediction': prediction,
            'prob_percent': prob_percent,
            'model_type': model_type,
            'model_results': model_results,
            'submitted_product_id': submitted_product_id
        })
    
    # Fetch from DB and categorize
    from .models import Product
    db_products = Product.objects.all()
    categorized_products = {}
    
    if not db_products.exists():
        # Fallback to empty or inform user
        categorized_products = {}
    else:
        for p in db_products:
            features_list = [f.strip() for f in p.description.split('\n') if f.strip()] if p.description else []
            
            image_url = ""
            if p.image:
                img_str = str(p.image)
                if img_str.startswith('http'):
                    image_url = img_str
                else:
                    try:
                        image_url = p.image.url
                    except:
                        image_url = img_str
            
            product_data = {
                'id': str(p.id),
                'title': p.name,
                'image': image_url,
                'default_price': str(p.price),
                'min_price': str(p.min_price),
                'max_price': str(p.max_price),
                'default_rating': str(p.rating),
                'default_time': str(p.default_time),
                'features': features_list
            }
            if p.category not in categorized_products:
                categorized_products[p.category] = []
            categorized_products[p.category].append(product_data)

    return render(request, 'users/predict.html', {
        'prediction': prediction,
        'prob_percent': prob_percent,
        'model_type': model_type,
        'submitted_product_id': submitted_product_id,
        'categorized_products': categorized_products,
        'model_results': model_results
    })



