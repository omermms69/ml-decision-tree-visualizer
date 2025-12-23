# Karar Ağacı Görselleştirici - ID3 & C4.5

Makine öğrenimi karar ağacı algoritmalarını öğretmek için interaktif web tabanlı görselleştirme aracı.

## ✨ Özellikler

- ✅ **ID3 Algoritması**: Information Gain kullanarak karar ağacı oluşturur
- ✅ **C4.5 Algoritması**: Gain Ratio kullanır, sürekli öznitelikleri işleyebilir
- ✅ **İnteraktif Görselleştirme**: D3.js ile ağaç yapısını görsel olarak gösterir
- ✅ **Adım Adım Mod**: Algoritmanın nasıl çalıştığını adım adım gösterir
- ✅ **CSV Yükleme**: Kendi veri setlerinizi yükleyebilirsiniz
- ✅ **Türkçe Karakter Desteği**: UTF-8 encoding ile Türkçe karakterler desteklenir
- ✅ **Modern UI/UX**: Bootstrap 5 ile responsive tasarım
- ✅ **Web Deploy**: Render.com/Heroku ile ücretsiz yayınlama
- ✅ **Metrik Gösterimi**: Ağaç derinliği, yaprak sayısı, entropy vb.

## Teknolojiler

### Backend
- Python 3.8+
- Flask 2.3.0
- Pandas 1.5.3
- NumPy 1.24.3

### Frontend
- HTML5 / CSS3
- JavaScript (ES6+)
- Bootstrap 5
- D3.js v7
- Chart.js

## Kurulum

```bash
cd ml-decision-tree-visualizer

# Sanal ortam olustur ve aktifestir
python -m venv venv
venv\Scripts\activate  # Windows

# Bagimliliklari yukle
pip install -r backend/requirements.txt
```

## Kullanim

```bash
python run.py
```

Tarayicinizda adresi acin: http://localhost:5000

## Ornek Veri Setleri

1. Weather Dataset: Klasik hava durumu veri seti (ID3 icin)
2. Play Tennis: Tenis oynama karari (ID3 icin)
3. Iris Dataset: Surekli oznitelikler icerir (C4.5 icin)

## Lisans

MIT License

---
Generated with Claude Code
