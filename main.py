# FastAPI - Main framework for building APIs
# Path - For path parameter validation
# HTTPException - To raise HTTP errors with status codes
# Query - For query parameter validation
from fastapi import FastAPI, Path, HTTPException, Query

# JSONResponse - To return JSON responses with custom status codes
from fastapi.responses import JSONResponse

# BaseModel - Base class for creating Pydantic models (data validation)
# Field - To add validation rules and metadata to fields
# computed_field - Decorator to create auto-calculated fields
from pydantic import BaseModel, Field, computed_field

# Annotated - Combines type hints with metadata (like Field)
# Literal - Restricts values to specific options (like enum)
# Optional - Makes a field optional (can be None)
from typing import Annotated, Literal, Optional

# json - Python's built-in module for reading/writing JSON files
import json

# Create the FastAPI application instance
app = FastAPI()


# ============================================
# PYDANTIC MODELS (Data Validation Schemas)
# ============================================

class Patient(BaseModel):
    """
    Patient model for creating and validating patient data.
    Pydantic automatically validates all fields when creating an instance.
    """

    # Annotated[type, Field(...)] combines type hint with validation rules
    # ... means the field is required
    # description shows in Swagger docs
    # examples provides example values in docs
    id: Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    
    name: Annotated[str, Field(..., description='Name of the patient')]
    
    city: Annotated[str, Field(..., description='City where the patient is living')]
    
    # gt=0 means greater than 0, lt=120 means less than 120
    age: Annotated[int, Field(..., gt=0, lt=120, description='Age of the patient')]
    
    # Literal restricts the value to only these options
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description='Gender of the patient')]
    
    # gt=0 ensures height must be positive
    height: Annotated[float, Field(..., gt=0, description='Height of the patient in mtrs')]
    
    weight: Annotated[float, Field(..., gt=0, description='Weight of the patient in kgs')]

    # @computed_field - This field is calculated automatically, not provided by user
    # @property - Makes this method accessible like an attribute (patient.bmi, not patient.bmi())
    @computed_field
    @property
    def bmi(self) -> float:
        """Calculate BMI: weight(kg) / height(m)^2"""
        bmi = round(self.weight / (self.height ** 2), 2)
        return bmi
    
    @computed_field
    @property
    def verdict(self) -> str:
        """Return health category based on BMI value"""
        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Overweight'  # Fixed: was incorrectly 'Normal'
        else:
            return 'Obese'
        
class PatientUpdate(BaseModel):
    """
    Model for updating patient data.
    All fields are Optional - only provided fields will be updated.
    This allows partial updates (PATCH-like behavior).
    """
    # Optional[str] means the field can be str or None
    # default=None makes it optional - if not provided, it's None
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]


# ============================================
# HELPER FUNCTIONS (Database Operations)
# ============================================

def load_data():
    """
    Load all patient data from the JSON file.
    Returns a dictionary where keys are patient IDs.
    """
    # 'r' = read mode
    # 'with' ensures the file is properly closed after reading
    with open('patients.json', 'r') as f:
        # json.load() reads JSON file and converts to Python dict
        data = json.load(f)
    return data


def save_data(data):
    """
    Save patient data to the JSON file.
    Overwrites the entire file with new data.
    """
    # 'w' = write mode (overwrites existing content)
    with open('patients.json', 'w') as f:
        # json.dump() converts Python dict to JSON and writes to file
        json.dump(data, f)
        

@app.get("/")
def hello():
    return {'message':'Patient Management System API'}

@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(..., description='ID of the patient in the DB', example='P001')):
    # load all the patients
    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail='Patient not found')

# Query parameters come after ? in URL: /sort?sort_by=height&order=asc
@app.get('/sort')
def sort_patients(
    # Query() defines a query parameter with validation
    # ... means required, 'asc' is a default value (optional)
    sort_by: str = Query(..., description='Sort on the basis of height, weight or bmi'),
    order: str = Query('asc', description='sort in asc or desc order')
):
    """
    Sort patients by a specified field.
    Example: /sort?sort_by=bmi&order=desc
    """
    # Define allowed sort fields
    valid_fields = ['height', 'weight', 'bmi']

    # Validate sort_by parameter
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f'Invalid field select from {valid_fields}')
    
    # Validate order parameter
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Invalid order select between asc and desc')
    
    # Load patient data
    data = load_data()

    # reverse=True for descending, False for ascending
    sort_order = True if order == 'desc' else False

    # sorted() returns a new sorted list
    # data.values() gets all patient records (without keys)
    # key=lambda x: x.get(sort_by, 0) - sorts by the specified field
    # lambda is an anonymous function: lambda input: output
    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data

# @app.post - Registers a POST endpoint (used for creating resources)
@app.post('/create')
def create_patient(patient: Patient):
    """
    Create a new patient.
    The 'patient' parameter automatically:
    1. Parses JSON from request body
    2. Validates against Patient model
    3. Returns 422 error if validation fails
    """
    # Load existing patients from database
    data = load_data()

    # Check if patient with this ID already exists
    if patient.id in data:
        # 400 Bad Request - client error
        raise HTTPException(status_code=400, detail='Patient already exists')

    # model_dump() converts Pydantic model to dictionary
    # exclude=['id'] removes 'id' from the dict (we use it as the key instead)
    data[patient.id] = patient.model_dump(exclude=['id'])

    # Save updated data to JSON file
    save_data(data)

    # 201 Created - standard response for successful resource creation
    return JSONResponse(status_code=201, content={'message': 'patient created successfully'})


# @app.put - Registers a PUT endpoint (used for updating resources)
@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate):
    """
    Update an existing patient.
    Supports partial updates - only provided fields are updated.
    Recalculates BMI and verdict after update.
    """
    # Load current data
    data = load_data()

    # Check if patient exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')
    
    # Get current patient info
    existing_patient_info = data[patient_id]

    # model_dump(exclude_unset=True) only includes fields that were actually provided
    # This enables partial updates - fields not sent stay unchanged
    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    # Merge updated fields into existing patient
    # .items() returns key-value pairs from dict
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    # Recalculate computed fields (BMI and verdict):
    # 1. Add ID back (needed to create Patient object)
    existing_patient_info['id'] = patient_id
    
    # 2. Create a new Patient object to trigger computed fields
    # **dict unpacks dict as keyword arguments: Patient(id='P001', name='John', ...)
    patient_pydantic_obj = Patient(**existing_patient_info)  # Fixed typo: pydandic -> pydantic
    
    # 3. Convert back to dict (now includes updated BMI and verdict)
    existing_patient_info = patient_pydantic_obj.model_dump(exclude='id')

    # Save updated patient to database
    data[patient_id] = existing_patient_info
    save_data(data)

    return JSONResponse(status_code=200, content={'message': 'patient updated'})

# @app.delete - Registers a DELETE endpoint (used for deleting resources)
@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    """
    Delete a patient by ID.
    Returns 404 if patient doesn't exist.
    """
    # Load current data
    data = load_data()

    # Check if patient exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')
    
    # del removes a key from dictionary
    del data[patient_id]

    # Save updated data (without deleted patient)
    save_data(data)

    # 200 OK with confirmation message
    # Could also use 204 No Content (no response body)
    return JSONResponse(status_code=200, content={'message': 'patient deleted'})


