from core.db import memory_db


class TravelComboRepo:
    """Handles database CRUD for travel combos."""

    def get_all(self):
        return memory_db.fetch_all("SELECT * FROM travel_combos ORDER BY created_at ASC")

    def get_by_id(self, combo_id: int):
        return memory_db.fetch_one("SELECT * FROM travel_combos WHERE id = ?", (combo_id,))

    def create(self, data: dict):
        query = """
            INSERT INTO travel_combos (title, description, category, base_price, inclusions, created_at)
            VALUES (?, ?, ?, ?, ?, datetime('now'))
        """
        params = (
            data["title"],
            data["description"],
            data["category"],
            data["base_price"],
            data["inclusions"],
        )
        return memory_db.execute(query, params)

    def update(self, combo_id: int, data: dict):
        query = """
            UPDATE travel_combos
            SET title = ?, description = ?, category = ?, base_price = ?, inclusions = ?
            WHERE id = ?
        """
        params = (
            data["title"],
            data["description"],
            data["category"],
            data["base_price"],
            data["inclusions"],
            combo_id,
        )
        memory_db.execute(query, params)
        return self.get_by_id(combo_id)

    def delete(self, combo_id: int):
        existing = self.get_by_id(combo_id)
        if not existing:
            return {"error": f"Travel combo {combo_id} not found"}

        memory_db.execute("DELETE FROM travel_combos WHERE id = ?", (combo_id,))
        return {"deleted": True}
