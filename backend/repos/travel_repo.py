# backend/repos/travel_repo.py
import os
import datetime
from typing import List, Dict, Any, Optional

# Use your SQLite wrapper and its shared instance
from core.sqlite_db import memory_db, init_db

# ensure DB and table exist
init_db()

DB_TABLE = "travel_combos"


class TravelComboRepo:
    def __init__(self):
        # memory_db is already configured with DB_FILE path in sqlite_db.py
        self.db = memory_db
        # ensure table exists (init_db already called above)

    def _row_to_dict(self, row: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if not row:
            return {}
        # row is already a dict because sqlite_db.dict_factory returns dict
        return {
            "id": row.get("id"),
            "title": row.get("title"),
            "description": row.get("description"),
            "category": row.get("category"),
            "base_price": row.get("base_price"),
            "inclusions": row.get("inclusions"),
            "created_at": row.get("created_at"),
            "updated_at": row.get("updated_at"),
        }

    def get_all(self) -> List[Dict[str, Any]]:
        sql = f"SELECT * FROM {DB_TABLE} ORDER BY id ASC;"
        rows = self.db.fetch_all(sql)
        return [self._row_to_dict(r) for r in rows]

    def get_by_id(self, id_: int) -> Optional[Dict[str, Any]]:
        sql = f"SELECT * FROM {DB_TABLE} WHERE id = ? LIMIT 1;"
        row = self.db.fetch_one(sql, (id_,))
        return self._row_to_dict(row) if row else None

    def create(self, data: Dict[str, Any]) -> int:
        now_iso = datetime.datetime.utcnow().isoformat()
        created = data.get("created_at") or now_iso
        updated = data.get("updated_at") or now_iso

        sql = f"""
        INSERT INTO {DB_TABLE} (title, description, category, base_price, inclusions, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """
        params = (
            data.get("title"),
            data.get("description"),
            data.get("category"),
            float(data.get("base_price")) if data.get("base_price") is not None else None,
            data.get("inclusions"),
            created,
            updated,
        )
        new_id = self.db.execute(sql, params)
        return int(new_id) if new_id is not None else -1

    def update(self, id_: int, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        now_iso = datetime.datetime.utcnow().isoformat()
        updated = update_data.get("updated_at") or now_iso

        sql = f"""
        UPDATE {DB_TABLE}
        SET title = ?, description = ?, category = ?, base_price = ?, inclusions = ?, updated_at = ?
        WHERE id = ?;
        """
        params = (
            update_data.get("title"),
            update_data.get("description"),
            update_data.get("category"),
            float(update_data.get("base_price")) if update_data.get("base_price") is not None else None,
            update_data.get("inclusions"),
            updated,
            id_,
        )
        self.db.execute(sql, params)
        return self.get_by_id(id_)

    def delete(self, id_: int) -> bool:
        sql = f"DELETE FROM {DB_TABLE} WHERE id = ?;"
        self.db.execute(sql, (id_,))
        return True

    def find_by_title(self, title: str) -> Optional[Dict[str, Any]]:
        sql = f"SELECT * FROM {DB_TABLE} WHERE LOWER(title) = LOWER(?) LIMIT 1;"
        row = self.db.fetch_one(sql, (title,))
        return self._row_to_dict(row) if row else None
