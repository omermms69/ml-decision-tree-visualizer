# Web'de Yayınlama Kılavuzu

Bu uygulama Render.com, Heroku veya PythonAnywhere üzerinde ücretsiz olarak yayınlanabilir.

## Render.com ile Yayınlama (Önerilen - Ücretsiz)

### Adım 1: GitHub'a Yükle

```bash
cd ml-decision-tree-visualizer
git init
git add .
git commit -m "Initial commit: Decision tree visualizer with Turkish support"
git remote add origin https://github.com/KULLANICI_ADINIZ/ml-decision-tree-visualizer.git
git push -u origin main
```

### Adım 2: Render.com'da Hesap Oluştur

1. https://render.com adresine git
2. GitHub ile giriş yap
3. "New +" > "Web Service" seç

### Adım 3: Repository Bağla

1. GitHub repository'nizi seçin
2. Ayarları yapın:
   - **Name**: decision-tree-visualizer
   - **Region**: Frankfurt (yakın bölge)
   - **Branch**: main
   - **Root Directory**: (boş bırak)
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn run:app`

### Adım 4: Environment Variables (Opsiyonel)

```
DEBUG=False
PORT=10000
```

### Adım 5: Deploy Et

"Create Web Service" butonuna tıklayın. Birkaç dakika içinde uygulamanız hazır!

URL: `https://decision-tree-visualizer-XXXX.onrender.com`

## Heroku ile Yayınlama

```bash
# Heroku CLI yükle ve giriş yap
heroku login

# Uygulama oluştur
heroku create decision-tree-viz

# Deploy et
git push heroku main

# Açhttps://decision-tree-viz-XXXX.herokuapp.com
```

## PythonAnywhere ile Yayınlama

1. https://www.pythonanywhere.com'da ücretsiz hesap oluştur
2. "Web" sekmesine git
3. "Add a new web app" tıkla
4. Flask seç
5. Kodları yükle:
   ```bash
   git clone https://github.com/KULLANICI_ADINIZ/ml-decision-tree-visualizer.git
   cd ml-decision-tree-visualizer
   pip install -r requirements.txt
   ```
6. WSGI dosyasını düzenle ve `run.py`'yi işaret ettir
7. Reload et

## Lokal Test

```bash
python run.py
# http://localhost:5000 aç
```

## Sorun Giderme

### Port Hatası
Render/Heroku `PORT` environment variable kullanır. `run.py` bunu otomatik halleder.

### Türkçe Karakter Sorunları
- CSV dosyalarını UTF-8 encoding ile kaydet
- Excel'den kaydetmek yerine "CSV UTF-8" seç

### Memory Hatası (Render Free Tier)
- Çok büyük veri setleri (>1000 satır) sorun çıkarabilir
- Örnekleme yaparak veri boyutunu azalt

## Özellikler

✅ Türkçe karakter desteği (UTF-8)
✅ ID3 ve C4.5 algoritmaları
✅ İnteraktif ağaç görselleştirme
✅ Adım adım algoritma takibi
✅ CSV dosya yükleme
✅ Responsive tasarım
✅ Ücretsiz web hosting

## Test Verisi

`musteri_verileri.csv` dosyası ile test edin:
- Türkçe karakterler düzgün görüntülenir
- Ağaç doğru çizilir
- Tüm nodlar görünür

## Güncelleme

```bash
git add .
git commit -m "Update: Fix bugs"
git push origin main
```

Render otomatik olarak yeniden deploy eder!
