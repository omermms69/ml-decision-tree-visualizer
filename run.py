"""Flask Application Starter"""
import os
from backend.app import app

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'

    print("=" * 60)
    print("ID3 & C4.5 Karar Ağacı Görselleştirici")
    print("=" * 60)
    print("")
    print(f"Uygulama başlatılıyor... Port: {port}")
    print(f"Tarayıcınızda http://localhost:{port} adresini açın")
    print("")
    print("=" * 60)

    app.run(debug=debug, host='0.0.0.0', port=port)
