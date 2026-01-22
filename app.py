# FastAPI - Main framework for building REST APIs
from fastapi import FastAPI

# JSONResponse - For returning JSON with custom status codes
from fastapi.responses import JSONResponse

# pickle - Python module for serializing/deserializing Python objects
# Used to save and load trained ML models
import pickle

# Pydantic imports for data validation
from pydantic import BaseModel, Field, computed_field

# Annotated - Combines type hints with metadata
# Literal - Restricts values to specific options
from typing import Annotated, Literal

# pandas - Data manipulation library, creates DataFrames for ML model input
import pandas as pd


# ============================================
# LOAD MACHINE LEARNING MODEL
# ============================================

# Load the trained model when the app starts
# 'rb' = read binary (pickle files are binary)
with open('model.pkl', 'rb') as f:
    # pickle.load() deserializes the saved model object
    model = pickle.load(f)


# Create FastAPI application instance
app = FastAPI()

# ============================================
# PYDANTIC MODEL (Input Validation)
# ============================================

class UserInput(BaseModel):
    """
    Validates user input for insurance premium prediction.
    All fields are required (...) with validation constraints.
    """
    # gt=0 (greater than 0), lt=120 (less than 120)
    age: Annotated[int, Field(..., gt=0, lt=120, description='Age of the user')]
    
    weight: Annotated[float, Field(..., gt=0, description='Weight of the user in kgs')]
    
    # le=2.5 (less than or equal to 2.5 meters)
    height: Annotated[float, Field(..., gt=0, le=2.5, description='Height of the user in meters')]
    
    # LPA = Lakhs Per Annum (Indian salary format)
    income_lpa: Annotated[float, Field(..., gt=0, description='Income of the user in LPA')]
    
    # bool = True or False
    smoker: Annotated[bool, Field(..., description='Is the user a smoker')]
    
    city: Annotated[str, Field(..., description='City where the user is living')]
    
    # Literal restricts to only these specific values
    # Fixed typo: 'bussiness_owner' -> 'business_owner'
    occupation: Annotated[Literal[
        'retired', 'freelancer', 'student', 'government_job', 
        'business_owner', 'unemployed', 'private_job'  # Fixed typo
    ], Field(..., description='Occupation of the user')]
    
    # ============================================
    # COMPUTED FIELDS (Auto-calculated features)
    # These are calculated automatically when the model is created
    # Used as features for the ML model
    # ============================================

    @computed_field
    @property
    def bmi(self) -> float:
        """Body Mass Index: weight(kg) / height(m)^2"""
        bmi = round(self.weight / (self.height ** 2), 2)
        return bmi
    
    @computed_field
    @property
    def lifestyle_risk(self) -> str:
        """
        Calculate lifestyle risk based on smoking and BMI.
        High risk: smoker + obese (BMI > 30)
        Medium risk: smoker + overweight (BMI > 27)
        Low risk: everything else
        """
        if self.smoker and self.bmi > 30:
            return 'high'
        elif self.smoker and self.bmi > 27:
            return 'medium'
        else:
            return 'low'
        
    @computed_field
    @property
    def age_group(self) -> str:
        """Categorize age into groups for the ML model"""
        if self.age < 18:
            return 'child'
        elif self.age < 45:
            return 'young_adult'
        elif self.age < 60:
            return 'adult'
        return 'senior'  # 60 and above
    
    @computed_field
    @property
    def city_tier(self) -> int:
        """
        Classify city into tiers (Indian city classification):
        Tier 1: Major metro cities (highest cost of living)
        Tier 2: Developing cities
        Tier 3: All other cities (lowest cost of living)
        """
        # Major metropolitan cities
        tier_1_cities = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune"]
        
        # Developing/growing cities
        tier_2_cities = [
            "Jaipur", "Chandigarh", "Indore", "Lucknow", "Patna", "Ranchi", "Visakhapatnam", "Coimbatore",
            "Bhopal", "Nagpur", "Vadodara", "Surat", "Rajkot", "Jodhpur", "Raipur", "Amritsar", "Varanasi",
            "Agra", "Dehradun", "Mysore", "Jabalpur", "Guwahati", "Thiruvananthapuram", "Ludhiana", "Nashik",
            "Allahabad", "Udaipur", "Aurangabad", "Hubli", "Belgaum", "Salem", "Vijayawada", "Tiruchirappalli",
            "Bhavnagar", "Gwalior", "Dhanbad", "Bareilly", "Aligarh", "Gaya", "Kozhikode", "Warangal",
            "Kolhapur", "Bilaspur", "Jalandhar", "Noida", "Guntur", "Asansol", "Siliguri"
        ]
        
        # Check which tier the city belongs to
        if self.city in tier_1_cities:
            return 1
        elif self.city in tier_2_cities:
            return 2
        else:
            return 3  # All other cities are Tier 3
        
# ============================================
# API ENDPOINTS
# ============================================

@app.get('/')
def home():
    """Root endpoint - Returns welcome message"""
    return JSONResponse(status_code=200, content={'message': 'Welcome to Insurance Premium Prediction API'})


@app.get('/health')
def health_check():
    """
    Health check endpoint.
    Used by monitoring tools to verify the API is running.
    """
    return {'status': 'OK'}


@app.post('/predict')
def predict_premium(data: UserInput):
    """
    Predict insurance premium category.
    
    Takes user information, extracts features (including computed fields),
    and returns a prediction from the ML model.
    
    Returns: 'Low', 'Medium', or 'High' premium category
    """
    # Create a DataFrame with the features the model expects
    # pd.DataFrame([{...}]) creates a single-row DataFrame
    # data.bmi, data.age_group, etc. are computed fields - calculated automatically!
    df = pd.DataFrame([{
        'bmi': data.bmi,                    # Computed from weight/height
        'age_group': data.age_group,        # Computed from age
        'lifestyle_risk': data.lifestyle_risk,  # Computed from smoker + bmi
        'city_tier': data.city_tier,        # Computed from city
        'income_lpa': data.income_lpa,      # Direct from input
        'occupation': data.occupation,      # Direct from input
    }])
    
    # model.predict() returns an array, [0] gets the first (only) prediction
    prediction = model.predict(df)[0]
    
    # Return the predicted category
    return JSONResponse(status_code=200, content={'predicted_category': prediction})


# ============================================
# RUN THE APPLICATION
# ============================================

# This block only runs if you execute: python app.py
# It doesn't run if you use: uvicorn app:app
if __name__ == "__main__":
    # Import uvicorn (ASGI server)
    import uvicorn
    # Run the app on localhost:8000
    uvicorn.run(app, host="127.0.0.1", port=8000)