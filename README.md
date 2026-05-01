# Ürün Görsel Arama Sistemi

CLIP modeli ile ürün fotoğraflarını vektöre dönüştürüp Qdrant'ta arayan yapı.

![Uygulama Ekran Görüntüsü](screenshot.jpg)

## Kurulum

### 1. Qdrant başlat (Docker)
```bash
docker run -d --name qdrant -p 6333:6333 -v ~/qdrant_storage:/qdrant/storage qdrant/qdrant
```

### 2. Python bağımlılıklarını yükle
```bash
cd /home/ubuntu/image_search
pip install -r requirements.txt
```

### 3. Environment ayarla
```bash
cp .env.example .env
```

## Kullanım

### Görselleri İndeksle

Arama yapılabilmesi için öncelikle `images/` klasörüne aranacak görselleri koymanız gerekir.

Eklediğiniz tüm görselleri indekslemek için aşağıdaki komutu çalıştırın:
```bash
python scripts/quick_index.py
```
Bu komut, `images/` klasöründeki görselleri tarar, vektöre dönüştürür ve Qdrant veritabanına yazar.

### Uygulamayı Çalıştır
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

Tarayıcıda `http://localhost:8080` adresine giderek arayüzü kullanabilirsiniz.

## API Endpoints

| Endpoint | Method | Açıklama |
|---|---|---|
| `/api/search` | POST | Görsel yükle, benzeyen ve tam eşleşen görselleri bul |
| `/api/stats` | GET | Qdrant koleksiyon istatistikleri |
| `/api/product-image/{image_name}` | GET | İlgili dosya adına sahip görseli getir |

## Eşleşme Mantığı

```text
CLIP Embedding → Qdrant (Cosine Similarity) → Eşik Değer Kontrolü
  ≥ 0.95 → Tam eşleşme
  ≥ 0.80 → Benzer ürün
```
