import os

print("Creating all remaining Python files...")

# Tum dosyalari olustur
files_created = []

# Config.py
with open('backend/config.py', 'w') as f:
    f.write('''"""Flask configuration"""
import os

class Config:
    SECRET_KEY = 'dev-secret-key'
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'csv'}
    SESSIONS = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS
''')
files_created.append('config.py')

# run.py
with open('run.py', 'w') as f:
    f.write('''"""Flask uygulamasini baslat"""
from backend.app import app

if __name__ == '__main__':
    print("=" * 60)
    print("ID3 & C4.5 Karar Agaci Gorsellestirme Uygulamasi")
    print("=" * 60)
    print("\nUygulama baslatiliyor...")
    print("Tarayicinizda http://localhost:5000 adresini acin\n")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
''')
files_created.append('run.py')

# .gitignore
with open('.gitignore', 'w') as f:
    f.write('''venv/
__pycache__/
*.pyc
backend/uploads/*.csv
*.log
.DS_Store
''')
files_created.append('.gitignore')

print(f"✓ Created {len(files_created)} files: {', '.join(files_created)}")
