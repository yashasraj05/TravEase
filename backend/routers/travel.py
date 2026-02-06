# routers/travel.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from repos.travel_repo import TravelComboRepo

router = APIRouter()
repo = TravelComboRepo()

# --- Pydantic Models ---
class ComboCreateUpdate(BaseModel):
    title: str
    description: str
    category: str
    base_price: float
    inclusions: str

class ComboResponse(ComboCreateUpdate):
    id: int
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


# --- Endpoints ---

@router.get("/combos", response_model=List[ComboResponse])
def get_all_combos():
    """Endpoint to get all travel combos."""
    try:
        return repo.get_all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch combos: {e}")

@router.post("/combos", response_model=ComboResponse, status_code=201)
def create_new_combo(combo_data: ComboCreateUpdate):
    """Endpoint to create a new travel combo."""
    try:
        new_id = repo.create(combo_data.dict())
        if new_id is None or (isinstance(new_id, int) and new_id <= 0):
            raise HTTPException(status_code=500, detail="Failed to create combo.")
        new_combo = repo.get_by_id(new_id)
        if not new_combo:
            raise HTTPException(status_code=500, detail="Failed to retrieve newly created combo.")
        return new_combo
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred while creating combo: {e}")

@router.get("/combos/{combo_id}", response_model=ComboResponse)
def get_combo(combo_id: int):
    """Gets a single combo by its ID."""
    try:
        combo = repo.get_by_id(combo_id)
        if not combo:
            raise HTTPException(status_code=404, detail="Combo not found")
        return combo
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving combo: {e}")

@router.put("/combos/{combo_id}", response_model=ComboResponse)
def update_existing_combo(combo_id: int, combo_data: ComboCreateUpdate):
    """Updates an existing combo."""
    try:
        # Compose update dict; repo.update expects full record fields (per your repo implementation)
        update_payload = combo_data.dict()
        # Keep updated_at handled by repo; pass through values
        updated_combo = repo.update(combo_id, update_payload)
        if not updated_combo:
            raise HTTPException(status_code=404, detail="Combo not found or update failed")
        return updated_combo
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating combo: {e}")

@router.delete("/combos/{combo_id}", response_model=Dict[str, str])
def delete_existing_combo(combo_id: int):
    """Deletes a combo."""
    try:
        result = repo.delete(combo_id)
        # repo.delete returns True on success in your repo implementation
        if result is True:
            return {"message": "Combo deleted successfully"}
        else:
            # If repo.delete returns something else (e.g., raises), treat as not found
            raise HTTPException(status_code=404, detail="Combo not found or could not be deleted")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting combo: {e}")
