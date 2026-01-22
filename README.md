# 🏥 Insurance Premium Prediction API

A FastAPI-based machine learning API that predicts insurance premium categories (Low, Medium, High) based on user health and demographic data.

## 🚀 Features

- **ML-Powered Predictions**: RandomForest classifier with sklearn Pipeline
- **Smart Feature Engineering**: Auto-calculates BMI, lifestyle risk, age group, and city tier
- **Input Validation**: Pydantic models with type hints and constraints
- **Interactive Docs**: Swagger UI at `/docs`

## 🛠️ Tech Stack

| Technology   | Purpose                            |
| ------------ | ---------------------------------- |
| FastAPI      | REST API framework                 |
| Pydantic     | Data validation                    |
| scikit-learn | ML model (RandomForest + Pipeline) |
| pandas       | Data processing                    |
| uvicorn      | ASGI server                        |

## 📦 Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd fastAPI

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows
.\.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 🏃 Running the API

```bash
python app.py
```

The API will be available at: http://127.0.0.1:8000

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

## 📡 API Endpoints

### `POST /predict`

Predicts insurance premium category based on user data.

#### Request Body

```json
{
  "age": 25,
  "weight": 70.5,
  "height": 1.75,
  "income_lpa": 8.5,
  "smoker": false,
  "city": "Mumbai",
  "occupation": "private_job"
}
```

#### Parameters

| Field        | Type   | Constraints | Description            |
| ------------ | ------ | ----------- | ---------------------- |
| `age`        | int    | 1-119       | Age in years           |
| `weight`     | float  | > 0         | Weight in kg           |
| `height`     | float  | 0-2.5       | Height in meters       |
| `income_lpa` | float  | > 0         | Annual income in Lakhs |
| `smoker`     | bool   | -           | Smoking status         |
| `city`       | string | -           | City of residence      |
| `occupation` | string | enum        | See options below      |

**Occupation Options**: `retired`, `freelancer`, `student`, `government_job`, `bussiness_owner`, `unemployed`, `private_job`

#### Response

```json
{
  "predicted_category": "Low"
}
```

**Categories**: `Low`, `Medium`, `High`

## 🧠 Feature Engineering

The API automatically computes these features from user input:

| Feature            | Calculation                                                           |
| ------------------ | --------------------------------------------------------------------- |
| **BMI**            | `weight / height²`                                                    |
| **Age Group**      | `child` (<18), `young_adult` (18-44), `adult` (45-59), `senior` (60+) |
| **Lifestyle Risk** | Based on smoking status and BMI                                       |
| **City Tier**      | Tier 1 (metros), Tier 2 (major cities), Tier 3 (others)               |

## 📁 Project Structure

```
fastAPI/
├── app.py                    # FastAPI application
├── model.pkl                 # Trained ML model
├── insurance.csv             # Training dataset
├── fastapi-ml-model.ipynb    # Model training notebook
├── requirements.txt          # Python dependencies
└── README.md                 # Documentation
```

## 🔬 Model Training

The model is trained in `fastapi-ml-model.ipynb` using:

- **Algorithm**: RandomForestClassifier
- **Pipeline**: ColumnTransformer + OneHotEncoder + StandardScaler
- **Features**: BMI, age_group, lifestyle_risk, city_tier, income_lpa, occupation
- **Target**: insurance_premium_category (Low/Medium/High)

To retrain the model:

1. Open `fastapi-ml-model.ipynb`
2. Run all cells
3. New `model.pkl` will be generated

## 📝 Example Usage

### Using cURL

```bash
curl -X POST "http://127.0.0.1:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "age": 30,
    "weight": 75,
    "height": 1.80,
    "income_lpa": 12,
    "smoker": false,
    "city": "Bangalore",
    "occupation": "private_job"
  }'
```

### Using Python

```python
import requests

response = requests.post(
    "http://127.0.0.1:8000/predict",
    json={
        "age": 30,
        "weight": 75,
        "height": 1.80,
        "income_lpa": 12,
        "smoker": False,
        "city": "Bangalore",
        "occupation": "private_job"
    }
)
print(response.json())  # {'predicted_category': 'Low'}
```

## 📄 License

MIT License

## 👤 Author

Built with ❤️ using FastAPI and scikit-learn
