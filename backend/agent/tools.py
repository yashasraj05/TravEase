# backend/agent/tools.py
import datetime
from collections import Counter
from typing import List, Dict, Any, Optional

from repos.travel_repo import TravelComboRepo

# single repo instance shared by tools
repo = TravelComboRepo()


# -------------------------
# Helper: parse timestamp
# -------------------------
def _parse_datetime(value) -> Optional[datetime.datetime]:
    """Convert value to datetime or return None. Accepts datetime, ISO strings, numeric epoch, common formats."""
    if value is None:
        return None
    if isinstance(value, datetime.datetime):
        return value
    # numeric epoch (seconds)
    if isinstance(value, (int, float)):
        try:
            return datetime.datetime.fromtimestamp(float(value))
        except Exception:
            return None
    if isinstance(value, str):
        s = value.strip()
        # try isoformat
        try:
            return datetime.datetime.fromisoformat(s)
        except Exception:
            pass
        # try some common formats
        fmts = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d",
            "%d-%m-%Y %H:%M:%S",
            "%d-%m-%Y",
            "%Y/%m/%d %H:%M:%S",
            "%Y/%m/%d",
        ]
        for fmt in fmts:
            try:
                return datetime.datetime.strptime(s, fmt)
            except Exception:
                continue
        # numeric string?
        try:
            ts = float(s)
            return datetime.datetime.fromtimestamp(ts)
        except Exception:
            return None
    return None


# -------------------------
# ANALYTICS TOOLS
# -------------------------
def get_combos() -> dict:
    combos = repo.get_all()
    return {"combos": combos, "count": len(combos), "message": f"Found {len(combos)} combos."}


def get_total_combos_count() -> dict:
    combos = repo.get_all()
    count = len(combos)
    return {"total_combos": count, "message": f"There are {count} total travel combos."}


def get_most_popular_category() -> dict:
    combos = repo.get_all()
    category_counts = Counter()
    for combo in combos:
        cat = combo.get("category") or ""
        if isinstance(cat, str):
            cats = [c.strip().lower() for c in cat.split(",") if c.strip()]
            category_counts.update(cats)
    if not category_counts:
        return {"error": "No categories found."}
    most_common = category_counts.most_common(1)[0]
    return {"category": most_common[0], "count": most_common[1], "message": f"The category with the most packages is '{most_common[0]}' with {most_common[1]} packages."}


def get_average_base_price() -> dict:
    combos = repo.get_all()
    if not combos:
        return {"average_price": 0, "count": 0, "message": "There are no packages to calculate an average price."}
    total = 0.0
    valid = 0
    for combo in combos:
        price = combo.get("base_price")
        if isinstance(price, (int, float)):
            total += float(price)
            valid += 1
        else:
            try:
                price_f = float(price)
                total += price_f
                valid += 1
            except Exception:
                continue
    if valid == 0:
        return {"average_price": 0, "count": 0, "message": "No packages with a valid price were found."}
    avg = total / valid
    return {"average_price": round(avg, 2), "total_packages_counted": valid, "message": f"The average base price across {valid} packages is ₹{avg:.2f}."}


# -------------------------
# CRUD TOOLS
# -------------------------
def add_travel_combo(title: str, description: str, category: str, base_price: float, inclusions: str) -> dict:
    try:
        now_iso = datetime.datetime.utcnow().isoformat()
        data = {
            "title": title,
            "description": description,
            "category": category,
            "base_price": float(base_price) if base_price is not None else None,
            "inclusions": inclusions,
            "created_at": now_iso,
            "updated_at": now_iso,
        }
        new_id = repo.create(data)
        if new_id == -1:
            return {"error": "Failed to create new combo."}
        return {"status": "success", "id": new_id, "message": f"Successfully added the new package: '{title}'."}
    except Exception as e:
        return {"error": f"Failed to add package: {str(e)}"}


def get_combos_by_category(category_name: str) -> dict:
    all_combos = repo.get_all()
    found = []
    search = category_name.strip().lower()
    for combo in all_combos:
        cat = combo.get("category") or ""
        if isinstance(cat, str):
            cats = [c.strip().lower() for c in cat.split(",")]
            if search in cats:
                found.append(combo)
    if not found:
        return {"found": False, "category": category_name, "message": f"Sorry, I couldn't find any packages for the category '{category_name}'."}
    return {"found": True, "count": len(found), "combos": found, "message": f"Found {len(found)} combos for '{category_name}'."}


def get_combos_more_than_price(price: float) -> dict:
    all_combos = repo.get_all()
    found = []
    try:
        min_price = float(price)
    except Exception:
        return {"error": "Invalid price format."}
    for combo in all_combos:
        price_val = combo.get("base_price")
        try:
            p = float(price_val)
            if p > min_price:
                found.append(combo)
        except Exception:
            continue
    if not found:
        return {"found": False, "price": min_price, "message": f"No packages found costing more than ₹{min_price}."}
    return {"found": True, "count": len(found), "combos": found, "message": f"Found {len(found)} combos costing more than ₹{min_price}."}


def update_combo_price_by_title(title: str, new_price: float) -> dict:
    all_combos = repo.get_all()
    search = title.strip().lower()
    target = None
    for combo in all_combos:
        t = combo.get("title") or ""
        if isinstance(t, str) and t.strip().lower() == search:
            target = combo
            break
    if not target:
        return {"error": f"Package named '{title}' not found."}
    try:
        update_data = target.copy()
        update_data["base_price"] = float(new_price)
        update_data["updated_at"] = datetime.datetime.utcnow().isoformat()
        updated = repo.update(target["id"], update_data)
        return {"status": "success", "updated_combo": updated, "message": f"Successfully updated the price for '{title}' to ₹{new_price}."}
    except Exception as e:
        return {"error": f"Failed to update package: {str(e)}"}


def remove_combo_by_title(title: str) -> dict:
    all_combos = repo.get_all()
    search = title.strip().lower()
    target = None
    for combo in all_combos:
        t = combo.get("title") or ""
        if isinstance(t, str) and t.strip().lower() == search:
            target = combo
            break
    if not target:
        return {"error": f"Package named '{title}' not found."}
    try:
        repo.delete(target["id"])
        return {"status": "success", "message": f"Package '{title}' has been successfully removed."}
    except Exception as e:
        return {"error": f"Failed to remove package: {str(e)}"}


# -------------------------
# AUDITING TOOLS (Challenge-4)
# -------------------------
def get_most_recent_combo() -> dict:
    all_combos = repo.get_all()
    latest = None
    latest_dt = None
    for combo in all_combos:
        created_val = combo.get("created_at") or combo.get("created") or combo.get("createdOn") or combo.get("created_on")
        dt = _parse_datetime(created_val)
        if dt is None:
            meta = combo.get("meta") or {}
            dt = _parse_datetime(meta.get("created_at") if isinstance(meta, dict) else None)
        if dt:
            if latest_dt is None or dt > latest_dt:
                latest_dt = dt
                latest = combo
    if not latest:
        return {"found": False, "message": "No package creation timestamps were found."}
    return {"found": True, "combo": latest, "created_at": latest_dt.isoformat(), "message": f"Most recently created package is '{latest.get('title')}' created at {latest_dt.isoformat()}."}


def get_combos_created_in_last_n_days(n_days: int = 30) -> dict:
    try:
        n_days = int(n_days)
    except Exception:
        return {"error": "Invalid days parameter. Provide an integer."}
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=n_days)
    all_combos = repo.get_all()
    found = []
    for combo in all_combos:
        created_val = combo.get("created_at") or combo.get("created") or combo.get("createdOn") or combo.get("created_on")
        dt = _parse_datetime(created_val)
        if dt and dt >= cutoff:
            found.append(combo)
        else:
            meta = combo.get("meta") or {}
            dt_m = _parse_datetime(meta.get("created_at") if isinstance(meta, dict) else None)
            if dt_m and dt_m >= cutoff:
                found.append(combo)
    if not found:
        return {"found": False, "count": 0, "days": n_days, "message": f"No packages were created in the last {n_days} days."}
    return {"found": True, "count": len(found), "days": n_days, "combos": found, "message": f"Found {len(found)} package(s) created in the last {n_days} days."}


def get_most_recently_updated_category() -> dict:
    all_combos = repo.get_all()
    latest = None
    latest_dt = None
    for combo in all_combos:
        updated_val = combo.get("updated_at") or combo.get("updated") or combo.get("modified") or combo.get("updatedOn") or combo.get("updated_on")
        dt = _parse_datetime(updated_val)
        if dt is None:
            meta = combo.get("meta") or {}
            dt = _parse_datetime(meta.get("updated_at") if isinstance(meta, dict) else None)
        if dt:
            if latest_dt is None or dt > latest_dt:
                latest_dt = dt
                latest = combo
    if not latest:
        return {"found": False, "message": "No package update timestamps were found."}
    category_field = latest.get("category") or ""
    categories = [c.strip() for c in category_field.split(",") if c.strip()] if isinstance(category_field, str) else []
    return {"found": True, "combo": latest, "updated_at": latest_dt.isoformat(), "categories": categories, "message": f"The most recently updated package is '{latest.get('title')}' updated at {latest_dt.isoformat()}. Category(ies): {', '.join(categories) if categories else 'N/A'}"}


def search_description_contains_word(word: str) -> dict:
    if not word or not isinstance(word, str):
        return {"error": "Please provide a search word."}
    keyword = word.strip().lower()
    if not keyword:
        return {"error": "Please provide a non-empty word to search."}
    all_combos = repo.get_all()
    found = []
    for combo in all_combos:
        desc = combo.get("description") or combo.get("desc") or ""
        if isinstance(desc, str) and keyword in desc.lower():
            found.append(combo)
    if not found:
        return {"found": False, "keyword": keyword, "message": f"No package descriptions contain the word '{keyword}'."}
    return {"found": True, "count": len(found), "keyword": keyword, "combos": found, "message": f"Found {len(found)} package(s) whose description contains '{keyword}'."}
