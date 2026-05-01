"""Application configuration loaded from environment variables."""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Central settings class reading from .env file."""

    # Qdrant
    QDRANT_URL: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_API_KEY: str = os.getenv("QDRANT_API_KEY", "")
    QDRANT_COLLECTION: str = os.getenv("QDRANT_COLLECTION", "products")

    # CLIP
    CLIP_MODEL: str = os.getenv("CLIP_MODEL", "clip-ViT-B-32")

    # Matching thresholds
    EXACT_MATCH_THRESHOLD: float = float(os.getenv("EXACT_MATCH_THRESHOLD", "0.95"))
    SIMILAR_THRESHOLD: float = float(os.getenv("SIMILAR_THRESHOLD", "0.80"))

    # Paths
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    IMAGES_DIR: str = os.path.join(BASE_DIR, "images")


settings = Settings()
