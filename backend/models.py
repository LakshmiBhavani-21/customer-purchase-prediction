from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text, Numeric
from sqlalchemy.orm import relationship
from backend.database import Base
import datetime

class UserRegistration(Base):
    __tablename__ = "user_registrations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    loginid = Column(String(100), unique=True, index=True)
    password = Column(String(100))
    mobile = Column(String(10), unique=True)
    email = Column(String(100), unique=True)
    locality = Column(String(100))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    status = Column(String(100), default="waiting")

class Product(Base):
    __tablename__ = "users_product"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255))
    category = Column(String(100))
    image = Column(String(255), nullable=True) # Django ImageField stores the path
    description = Column(Text, nullable=True)
    price = Column(Float)
    min_price = Column(Float, default=0.0)
    max_price = Column(Float, default=1000.0)
    rating = Column(Float, default=0.0)
    default_time = Column(Integer, default=120)

class Interaction(Base):
    __tablename__ = "users_interaction"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_registrations.id"))
    product_id = Column(Integer, ForeignKey("users_product.id"))
    coupon_discount_level = Column(String(10))
    quantity_discount_level = Column(String(10))
    added_to_cart = Column(Boolean, default=False)
    time_of_interaction = Column(String(10))
    device = Column(String(10))
    purchased = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
