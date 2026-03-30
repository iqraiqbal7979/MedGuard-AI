from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys
import os

# All modules import karo
sys.path.append(os.path.dirname(__file__))
from drug_checker import check_interaction
from drug_detail import get_medicine_detail
from alternatives import get_alternatives
from charts import get_side_effects

# ─────────────────────────────────────────
# FastAPI App
# ─────────────────────────────────────────
app = FastAPI(
    title="MedGuard AI API",
    description="AI-Powered Medical Safety Assistant API",
    version="1.0.0"
)

# CORS — Streamlit se connect hone ke liye
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────
# Request Models
# ─────────────────────────────────────────
class InteractionRequest(BaseModel):
    drug1: str
    drug2: str

class MedicineRequest(BaseModel):
    drug_name: str

class AlternativeRequest(BaseModel):
    drug_to_replace: str
    other_drug: str

# ─────────────────────────────────────────
# Routes
# ─────────────────────────────────────────

@app.get("/")
def home():
    return {
        "message": "💊 MedGuard AI API is running!",
        "version": "1.0.0",
        "endpoints": [
            "/interaction",
            "/detail",
            "/alternatives",
            "/side-effects"
        ]
    }

# ─────────────────────────────────────────
# 1: Drug Interaction Check
# ─────────────────────────────────────────
@app.post("/interaction")
def interaction_check(request: InteractionRequest):
    """
    Check if two drugs interact with each other.
    """
    try:
        result = check_interaction(request.drug1, request.drug2)
        return {
            "status": "success",
            "data": result
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# ─────────────────────────────────────────
# 2: Medicine Detail
# ─────────────────────────────────────────
@app.post("/detail")
def medicine_detail(request: MedicineRequest):
    """
    Get complete details of a medicine.
    """
    try:
        info = get_medicine_detail(request.drug_name)
        return {
            "status": "success",
            "data": info
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# ─────────────────────────────────────────
# 3: Medicine Alternatives
# ─────────────────────────────────────────
@app.post("/alternatives")
def medicine_alternatives(request: AlternativeRequest):
    """
    Find safe alternatives for a medicine.
    """
    try:
        alternatives = get_alternatives(request.drug_to_replace)

        safe   = []
        unsafe = []

        for alt in alternatives:
            result = check_interaction(alt, request.other_drug)
            if result.get('interactions_found'):
                unsafe.append(alt)
            elif 'error' not in result:
                safe.append(alt)

        return {
            "status": "success",
            "data": {
                "drug_to_replace": request.drug_to_replace,
                "other_drug":      request.other_drug,
                "safe":            safe,
                "unsafe":          unsafe
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# ─────────────────────────────────────────
# 4: Side Effects
# ─────────────────────────────────────────
@app.post("/side-effects")
def side_effects(request: MedicineRequest):
    """
    Get side effects data for a medicine.
    """
    try:
        from charts import get_side_effects
        data = get_side_effects(request.drug_name)

        if not data:
            return {
                "status": "error",
                "message": f"No side effects data found for '{request.drug_name}'"
            }

        return {
            "status": "success",
            "data": data
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# ─────────────────────────────────────────
# Run
# ─────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)