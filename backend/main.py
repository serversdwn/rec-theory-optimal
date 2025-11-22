"""
FastAPI main application for preflop solver viewer.

This backend serves normalized HRC solver data through a REST API.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from backend.routers import nodes_router
from backend.services.node_service import node_service
from loader import load_raw_nodes, normalize_nodes
from loader.normalize import save_normalized_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for the FastAPI application.
    Loads and normalizes solver data on startup.
    """
    print("\n" + "="*60)
    print("🚀 Starting Preflop Solver Viewer Backend")
    print("="*60 + "\n")

    # Check if compiled database exists
    compiled_db_path = "data/compiled/nodes.json"
    compiled_db = Path(compiled_db_path)

    if not compiled_db.exists():
        print("📦 Compiled database not found. Loading raw nodes...")
        raw_nodes = load_raw_nodes("data/raw_nodes")

        if raw_nodes:
            print("🔄 Normalizing nodes...")
            normalized_db = normalize_nodes(raw_nodes)
            save_normalized_db(normalized_db, compiled_db_path)
        else:
            print("⚠️  No raw nodes found. Starting with empty database.")
            print("    Place your HRC JSON exports in data/raw_nodes/")

    # Load nodes into service
    print("📖 Loading nodes into service...")
    node_service.load_nodes(compiled_db_path)

    print("\n" + "="*60)
    print("✅ Backend ready!")
    print("="*60 + "\n")

    yield

    print("\n👋 Shutting down backend...")


# Create FastAPI app
app = FastAPI(
    title="Preflop Solver Viewer API",
    description="API for viewing HRC preflop solver ranges",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(nodes_router)

# Serve frontend static files
frontend_path = project_root / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")


@app.get("/api")
async def root():
    """Root API endpoint."""
    return {
        "message": "Preflop Solver Viewer API",
        "version": "1.0.0",
        "endpoints": {
            "nodes": "/api/nodes",
            "node_detail": "/api/node/{node_id}",
            "node_range": "/api/node/{node_id}/range",
            "filtered_range": "/api/node/{node_id}/action/{action}",
            "health": "/api/health"
        }
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
