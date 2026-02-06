import os
import uvicorn
from core.sqlite_db import SQLiteDB, init_db
from google.adk.cli.fast_api import get_fast_api_app
from fastapi.middleware.cors import CORSMiddleware
# from services import travel_service  <-- THIS LINE IS NOW GONE
from routers import travel

# === THIS IS THE FIX ===
# 1. Get the project's ROOT directory (one level up from /backend)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
# =======================

# Configure allowed origins for CORS - Add your domains here
ALLOWED_ORIGINS = ["*"]  # Only for dev; restrict later

SERVE_WEB_INTERFACE = True

# --- Initialize the Database ---
init_db()
# -------------------------------

# Create app via ADK wrapper
app = get_fast_api_app(
    # 2. Tell ADK to look for agents in the PROJECT_ROOT
    agents_dir=PROJECT_ROOT, 
    allow_origins=ALLOWED_ORIGINS,
    web=SERVE_WEB_INTERFACE,
)

# ✅ Add CORS middleware manually
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(travel.router, prefix="/travel", tags=["Travel Experience"])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))