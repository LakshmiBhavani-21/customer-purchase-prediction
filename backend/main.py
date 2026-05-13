from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import auth, products, predictions, admin
from backend.database import engine, Base

# Create tables if they don't exist (though we use existing ones)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Customer Purchasing API", version="1.0.0")

# CORS setup for mobile app/frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(products.router)
app.include_router(predictions.router)
app.include_router(admin.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Customer Purchasing Backend API"}
