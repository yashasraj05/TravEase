import json
import ast
from services import travel_service

def get_combos() -> dict:
    return  travel_service.list_combos()

