"""FastAPI application – Product Image Search API."""

import logging
import os
import time

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.embeddings import get_image_embedding_from_bytes
from app.matching import classify_results
from app.models import ProductOut, SearchResponse, StatsResponse
from app.vector_store import get_collection_stats, search_similar

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# FastAPI App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Ürün Görsel Arama",
    description="Upload a product photo to find matching or similar products.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------
@app.on_event("startup")
async def startup():
    """Application startup event."""
    logger.info("Application started. Images dir: %s", settings.IMAGES_DIR)


# ---------------------------------------------------------------------------
# API Routes
# ---------------------------------------------------------------------------
@app.post("/api/search", response_model=SearchResponse)
async def search_product(file: UploadFile = File(...)):
    """Upload an image and search for matching/similar products.

    Returns exact matches (score >= 0.95) and similar products (score >= 0.80).
    """
    start = time.time()

    # Read uploaded image bytes
    raw = await file.read()
    logger.info("Received image: %s (%d bytes)", file.filename, len(raw))

    # Generate CLIP embedding
    vector = get_image_embedding_from_bytes(raw)

    # Search Qdrant
    results = search_similar(vector, limit=20)

    # Classify into exact / similar
    exact_raw, similar_raw = classify_results(results)

    def to_product_out(r):
        payload = r.get("payload", {})
        return ProductOut(
            id=str(r.get("id", "")),
            brand=payload.get("brand", ""),
            name=payload.get("name", ""),
            description=payload.get("description", ""),
            category=payload.get("category", ""),
            image_path=payload.get("image_path", ""),
            score=round(r.get("score", 0), 4),
        )

    return SearchResponse(
        exact_matches=[to_product_out(r) for r in exact_raw],
        similar_products=[to_product_out(r) for r in similar_raw],
        query_time_ms=round((time.time() - start) * 1000, 2),
    )


@app.get("/api/stats", response_model=StatsResponse)
async def stats():
    """Return collection statistics."""
    return StatsResponse(
        vectors_in_qdrant=get_collection_stats(),
    )


@app.get("/api/product-image/{image_name}")
async def get_product_image(image_name: str):
    """Serve a product image by its filename."""
    image_path = os.path.join(settings.IMAGES_DIR, image_name)

    if not os.path.exists(image_path):
        return JSONResponse({"error": f"Image file not found: {image_name}"}, status_code=404)

    return FileResponse(image_path)


# ---------------------------------------------------------------------------
# Static Files & Frontend
# ---------------------------------------------------------------------------
STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")

# Serve the frontend
@app.get("/")
async def serve_index():
    """Serve the main HTML page."""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


# Mount static files AFTER routes so explicit routes take priority
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
