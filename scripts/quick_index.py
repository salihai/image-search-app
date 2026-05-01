#!/usr/bin/env python3
"""Quick indexing: images/ → CLIP embeddings → Qdrant.

PostgreSQL bağımlılığı YOK. Doğrudan images/ klasöründeki görselleri
CLIP ile vektöre çevirip Qdrant'a yazar.

Kullanım:
    python3 scripts/quick_index.py
"""

import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import settings
from app.embeddings import get_image_embedding_from_path, get_model
from app.vector_store import ensure_collection, get_client, get_collection_stats

from qdrant_client.http.models import PointStruct

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}


def main():
    images_dir = settings.IMAGES_DIR
    print(f"📁 Görseller klasörü: {images_dir}")

    # Görselleri bul
    files = sorted(
        f for f in os.listdir(images_dir)
        if os.path.splitext(f)[1].lower() in IMAGE_EXTENSIONS
    )

    if not files:
        print("❌ images/ klasöründe görsel bulunamadı!")
        print(f"   Görselleri şuraya koyun: {images_dir}")
        return

    print(f"🖼  {len(files)} görsel bulundu: {', '.join(files)}")

    # Modeli yükle
    print("\n🤖 CLIP modeli yükleniyor...")
    from app.embeddings import get_embedding_dimension
    vector_size = get_embedding_dimension()
    print(f"   Model: {settings.CLIP_MODEL} (dim={vector_size})")

    # Koleksiyonu oluştur
    print(f"\n📦 Qdrant koleksiyonu: {settings.QDRANT_COLLECTION}")
    ensure_collection(vector_size=vector_size)

    # Her görsel için embedding oluştur ve Qdrant'a yaz
    client = get_client()
    points = []

    for i, fname in enumerate(files, 1):
        fpath = os.path.join(images_dir, fname)
        name = os.path.splitext(fname)[0]
        print(f"\n[{i}/{len(files)}] 🔄 {fname}")

        try:
            vector = get_image_embedding_from_path(fpath)
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"image-{fname}"))

            points.append(PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "filename": fname,
                    "name": name,
                    "image_path": fname,
                    "brand": "",
                    "category": "",
                },
            ))
            print(f"   ✅ Embedding oluşturuldu ({len(vector)} dim)")
        except Exception as e:
            print(f"   ❌ Hata: {e}")

    if points:
        client.upsert(
            collection_name=settings.QDRANT_COLLECTION,
            points=points,
        )
        print(f"\n🚀 {len(points)} görsel Qdrant'a yüklendi!")

    # İstatistikleri göster
    stats = get_collection_stats()
    if "error" in stats and stats["status"] == "Hata":
        print(f"\n⚠️  Koleksiyon bilgileri alınamadı: {stats['error']}")
    else:
        print(f"\n📊 Koleksiyon durumu:")
        print(f"   Toplam vektör: {stats.get('points_count', '?')}")
        print(f"   Durum: {stats.get('status', '?')}")
    print("\n✨ Tamamlandı!")


if __name__ == "__main__":
    main()
