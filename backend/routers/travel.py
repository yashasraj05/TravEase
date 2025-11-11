from fastapi import APIRouter, HTTPException
from services import travel_service
from models.data_model import TravelCombo


router = APIRouter()

@router.post("/", response_model=dict)
def create_combo(combo: TravelCombo):
    """Create a new travel combo."""
    new_combo = travel_service.create_combo(combo.dict())
    return new_combo


@router.get("/", response_model=list)
def list_combos():
    """Get all travel combos."""
    return travel_service.list_combos()


@router.get("/{combo_id}", response_model=dict)
def get_combo(combo_id: int):
    """Get a single combo by ID."""
    combo = travel_service.get_combo(combo_id)
    if not combo:
        raise HTTPException(status_code=404, detail="Combo not found")
    return combo


@router.put("/{combo_id}", response_model=dict)
def update_combo(combo_id: int, combo: TravelCombo):
    """Update an existing travel combo."""
    updated = travel_service.update_combo(combo_id, combo.dict())
    if not updated:
        raise HTTPException(status_code=404, detail="Combo not found")
    return updated


@router.delete("/{combo_id}", response_model=dict)
def delete_combo(combo_id: int):
    """Delete a travel combo."""
    deleted = travel_service.delete_combo(combo_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Combo not found")
    return {"message": "Combo deleted successfully"}
