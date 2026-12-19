"""
Pengaturan utama Django untuk proyek Sistem Informasi Posyandu (config).

Dibuat dengan 'django-admin startproject' menggunakan Django 5.2.20.
Dokumentasi lengkap: https://docs.djangoproject.com/en/5.2/topics/settings/
"""

import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

# Menentukan direktori akar proyek (folder posyandu_api/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Memuat variabel lingkungan dari file .env di folder utama proyek
load_dotenv(BASE_DIR / '.env')


# ==============================================================================
# 1. PENGATURAN KEAMANAN & ENVIRONMENT
# ==============================================================================

# Kunci rahasia untuk enkripsi sesi, token, dan keamanan internal Django.
# Membaca dari .env terlebih dahulu; jika tidak ada, memakai kunci bawaan.
SECRET_KEY = os.getenv(
    'SECRET_KEY',
    'django-insecure-lc^#nfrr_j5$uqx_#=j#%sq^_v_wfw#kazd$^s67@c_lvut26p',
)

# Mode debug: True saat pengembangan (menampilkan detail error).
# Wajib diubah menjadi False di .env saat aplikasi sudah dipakai operasional.
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

# Daftar alamat host/IP yang diizinkan mengakses aplikasi ini.
# Dipisahkan dengan tanda koma di dalam .env.
ALLOWED_HOSTS = os.getenv(
    'ALLOWED_HOSTS',
    'localhost,127.0.0.1,0.0.0.0',
).split(',')


# ==============================================================================
# 2. DAFTAR APLIKASI (INSTALLED_APPS)
# ==============================================================================

INSTALLED_APPS = [
    # Aplikasi bawaan Django
    'django.contrib.admin',           # Panel admin bawaan Django
    'django.contrib.auth',            # Sistem autentikasi & hak akses
    'django.contrib.contenttypes',    # Manajemen tipe model database
    'django.contrib.sessions',        # Manajemen sesi pengguna
    'django.contrib.messages',        # Notifikasi pesan sementara
    'django.contrib.staticfiles',     # Pengelolaan file statis (CSS, JS, gambar)

    # Pustaka pihak ketiga (Third-party)
    'rest_framework',                 # Django REST Framework (pembuat API)
    'rest_framework_simplejwt',       # Autentikasi API berbasis token JWT
    'django_filters',                 # Filter data dinamis pada endpoint API
    'drf_spectacular',                # Dokumentasi API otomatis (OpenAPI / Swagger)

    # Aplikasi internal proyek Posyandu (modular di dalam folder apps/)
    'apps.core',                      # Pondasi bersama (TimeStampedModel & Profil Posyandu)
    'apps.users',                     # Custom User & manajemen Role (Admin/Bidan/Kader/Viewer)
    'apps.sasaran',                   # Data master Keluarga/KK, Balita, dan Ibu Hamil
    'apps.layanan',
    'apps.pemeriksaan',
    'apps.laporan',                   # Jadwal buka Posyandu & master jenis layanan
]


# ==============================================================================
# 3. MIDDLEWARE (PERANTARA REQUEST & RESPONSE)
# ==============================================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',            # Keamanan dasar HTTP
    'django.contrib.sessions.middleware.SessionMiddleware',     # Mengaktifkan sesi
    'django.middleware.common.CommonMiddleware',                # Normalisasi URL & header umum
    'django.middleware.csrf.CsrfViewMiddleware',                # Proteksi serangan CSRF
    'django.contrib.auth.middleware.AuthenticationMiddleware',  # Menghubungkan user ke request
    'django.contrib.messages.middleware.MessageMiddleware',     # Mengaktifkan pesan flash
    'django.middleware.clickjacking.XFrameOptionsMiddleware',   # Proteksi clickjacking
]

# File pusat pengaturan routing URL
ROOT_URLCONF = 'config.urls'

# Pengaturan sistem template HTML (berguna saat masuk tahap frontend ringan nanti)
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Folder template global jika diperlukan
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Entry point untuk server WSGI
WSGI_APPLICATION = 'config.wsgi.application'


# ==============================================================================
# 4. DATABASE (POSTGRESQL 16 DI DOCKER)
# ==============================================================================

# Seluruh kredensial dibaca dari file .env agar aman dan mudah diubah.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('POSTGRES_DB', 'posyandu_db'),
        'USER': os.getenv('POSTGRES_USER', 'posyandu_user'),
        'PASSWORD': os.getenv('POSTGRES_PASSWORD', 'posyandu_pass_lokal'),
        'HOST': os.getenv('POSTGRES_HOST', 'db'),   # 'db' adalah nama service di docker-compose.yml
        'PORT': os.getenv('POSTGRES_PORT', '5432'),
    }
}


# ==============================================================================
# 5. PENGGUNA KUSTOM & VALIDASI PASSWORD
# ==============================================================================

# Memberi tahu Django agar menggunakan model User milik kita (di apps/users/models.py)
AUTH_USER_MODEL = 'users.User'

# Aturan keamanan password bawaan Django
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# ==============================================================================
# 6. BAHASA, ZONA WAKTU & LOKALISASI
# ==============================================================================

LANGUAGE_CODE = 'id'            # Bahasa antarmuka & pesan error (Indonesia)
TIME_ZONE = 'Asia/Makassar'     # Zona waktu WITA (Lombok / Bali / Indonesia Tengah)
USE_I18N = True                 # Mengaktifkan sistem terjemahan
USE_TZ = True                   # Menyimpan waktu secara konsisten dengan timezone


# ==============================================================================
# 7. FILE STATIS (OFFLINE-READY) & MEDIA UPLOAD
# ==============================================================================

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'      # Lokasi kumpul file statis saat collectstatic
STATICFILES_DIRS = [BASE_DIR / "static"]                    # Nanti diisi folder static lokal (CSS/JS tanpa CDN)
TEMPLATES[0]["DIRS"] = [BASE_DIR / "templates"]
# Folder untuk menyimpan file upload (misal: logo Posyandu untuk kop surat)

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"



MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Tipe primary key default untuk semua tabel (64-bit integer)
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ==============================================================================
# 8. DJANGO REST FRAMEWORK (DRF), JWT & DOKUMENTASI API
# ==============================================================================

REST_FRAMEWORK = {
    # Metode autentikasi default: menggunakan token JWT
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    # Izin default: semua endpoint wajib login kecuali dibuka secara eksplisit
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    # Dukungan filter, pencarian teks, dan pengurutan data otomatis di API
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
    # Generator skema OpenAPI otomatis untuk Swagger UI
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# Pengaturan masa berlaku token JWT
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=12),   # Token akses berlaku 12 jam (cukup 1 sesi posyandu)
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),    # Token penyegar berlaku 7 hari
}

# Metadata dokumentasi API (Swagger UI)
SPECTACULAR_SETTINGS = {
    'TITLE': 'API Sistem Informasi Posyandu',
    'DESCRIPTION': 'Backend REST API modular dan offline-ready untuk pengelolaan data Posyandu.',
    'VERSION': '1.0.0',
}