from typing import List, Dict, Optional
from repos.travel_repo import TravelComboRepo

# Instantiate repository once
repo = TravelComboRepo()

def create_combo(data: Dict) -> Dict:
    """Create a new travel combo."""
    combo_id = repo.create(data)
    return repo.get_by_id(combo_id)


def list_combos() -> List[Dict]:
    """Fetch all travel combos."""
    return repo.get_all()


def get_combo(combo_id: int) -> Optional[Dict]:
    """Fetch a single travel combo by ID."""
    return repo.get_by_id(combo_id)


def update_combo(combo_id: int, data: Dict) -> Optional[Dict]:
    """Update an existing travel combo."""
    existing = repo.get_by_id(combo_id)
    if not existing:
        return None
    updated = repo.update(combo_id, data)
    return updated


def delete_combo(combo_id: int) -> bool:
    """Delete a travel combo."""
    existing = repo.get_by_id(combo_id)
    if not existing:
        return False
    repo.delete(combo_id)
    return True
