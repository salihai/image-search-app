"""CLIP model wrapper for generating image embeddings."""

import logging
from io import BytesIO
from typing import List

from PIL import Image
from sentence_transformers import SentenceTransformer

from app.config import settings

logger = logging.getLogger(__name__)

# Singleton model instance
_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    """Load the CLIP model once and cache it."""
    global _model
    if _model is None:
        logger.info("Loading CLIP model: %s ...", settings.CLIP_MODEL)
        _model = SentenceTransformer(settings.CLIP_MODEL)
        logger.info("CLIP model loaded successfully.")
    return _model


def get_image_embedding(image: Image.Image) -> List[float]:
    """Generate a normalized embedding for a single PIL Image."""
    model = get_model()
    embedding = model.encode(image, normalize_embeddings=True)
    return embedding.tolist()


def get_embedding_dimension() -> int:
    """Get the dimension of the embedding vector."""
    model = get_model()
    dim = model.get_sentence_embedding_dimension()
    if dim is None:
        # clip-ViT-B-32 için bilinen değer
        if settings.CLIP_MODEL == "clip-ViT-B-32":
            return 512
        
        # Encoding a standard sized image as a fallback
        sample_img = Image.new('RGB', (224, 224))
        sample_emb = model.encode(sample_img)
        dim = len(sample_emb)
    return dim


def get_image_embedding_from_bytes(raw_bytes: bytes) -> List[float]:
    """Generate an embedding from raw image bytes (e.g. file upload)."""
    image = Image.open(BytesIO(raw_bytes)).convert("RGB")
    return get_image_embedding(image)


def get_image_embedding_from_path(image_path: str) -> List[float]:
    """Generate an embedding from a file path."""
    image = Image.open(image_path).convert("RGB")
    return get_image_embedding(image)
