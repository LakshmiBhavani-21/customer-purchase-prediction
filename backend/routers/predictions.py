from fastapi import APIRouter, Depends, HTTPException
import joblib
import os
import pandas as pd
import numpy as np
from backend import schemas, models
from sqlalchemy.orm import Session
from backend.database import get_db

router = APIRouter(prefix="/predictions", tags=["predictions"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@router.post("/predict", response_model=schemas.PredictionResponse)
def predict(input_data: schemas.PredictionInput):
    model_name = input_data.model_type
    model_filename = model_name.lower().replace(' ', '_') + '_model.pkl'
    model_path = os.path.join(BASE_DIR, model_filename)
    
    if not os.path.exists(model_path):
        # Try fallback
        model_path = os.path.join(BASE_DIR, 'random_forest_model.pkl')
        if not os.path.exists(model_path):
            raise HTTPException(status_code=404, detail="Model files not found. Please train models first.")

    try:
        model = joblib.load(model_path)
        label_encoders = joblib.load(os.path.join(BASE_DIR, 'label_encoders.pkl'))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading models: {str(e)}")

    # Prepare input for prediction
    data = {
        'Coupon Discount Level': input_data.coupon,
        'Quantity Discount Level': input_data.quantity,
        'Time on Page (seconds)': input_data.time,
        'Added to Cart': input_data.cart,
        'Time of Interaction': input_data.interaction,
        'Device': input_data.device,
        'Product Price ($)': input_data.price,
        'Product Rating (stars)': input_data.rating
    }

    # Encode categorical features
    for col in label_encoders:
        encoder = label_encoders[col]
        val = data[col]
        if val in encoder.classes_:
            data[col] = encoder.transform([val])[0]
        else:
            # Handle unseen labels by assigning the first class or a default
            # (Better would be to rebuild or have an 'Unknown' class)
            data[col] = encoder.transform([encoder.classes_[0]])[0]

    features = [
        'Coupon Discount Level', 'Quantity Discount Level',
        'Time on Page (seconds)', 'Added to Cart', 'Time of Interaction',
        'Device', 'Product Price ($)', 'Product Rating (stars)'
    ]
    
    X = pd.DataFrame([data])[features]
    prediction_val = model.predict(X)[0]
    prob_class_1 = model.predict_proba(X)[0][1]
    
    if prediction_val == 1:
        prediction_text = 'Customer Likely to Purchase'
        confidence = prob_class_1
        color = "#177114"
    else:
        prediction_text = 'Customer Not Likely to Purchase'
        confidence = 1 - prob_class_1
        color = "#B12704"
        
    return schemas.PredictionResponse(
        prediction=prediction_text,
        prob_percent=round(confidence * 100, 2),
        color=color,
        product_id=input_data.product_id
    )
