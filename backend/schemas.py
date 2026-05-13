from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str
    loginid: str
    mobile: str
    email: str
    locality: str
    address: str
    city: str
    state: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    status: str

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    loginid: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class ProductBase(BaseModel):
    name: str
    category: str
    price: float
    min_price: float = 0.0
    max_price: float = 1000.0
    rating: float = 0.0
    default_time: int = 120
    description: Optional[str] = None

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: int
    image: Optional[str] = None

    class Config:
        from_attributes = True

class PredictionInput(BaseModel):
    coupon: str = "0%"
    quantity: str = "None"
    time: int = 0
    cart: str = "No"
    interaction: str = "Monday 08 AM"
    device: str = "Mobile"
    price: float = 0.0
    rating: float = 0.0
    model_type: str = "Random Forest"
    product_id: Optional[int] = None

class PredictionResponse(BaseModel):
    prediction: str
    prob_percent: float
    color: str
    product_id: Optional[int] = None
