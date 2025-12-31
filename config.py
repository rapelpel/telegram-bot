import os
from dotenv import load_dotenv

# Load file .env
load_dotenv()

# Ambil data dari .env
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")
SESSION_NAME = os.getenv("SESSION_NAME", "bot_session")
PHONE_NUMBER = os.getenv("PHONE_NUMBER")

# Target title: dipastikan huruf kecil dan tanpa spasi tambahan
TARGET_TITLE = os.getenv("TARGET_TITLE", "bt").lower().strip()

# Delay hapus: pastikan berupa angka float
try:
    DELETE_DELAY = float(os.getenv("DELETE_DELAY", 0.5))
except:
    DELETE_DELAY = 0.5

# Owner ID
OWNER_ID = int(os.getenv("OWNER_ID"))

# Parse ALLOWED_GROUPS dari .env
allowed_groups_str = os.getenv("ALLOWED_GROUPS", "")
if allowed_groups_str:
    ALLOWED_GROUPS = [int(gid.strip()) for gid in allowed_groups_str.split(",")]
else:
    ALLOWED_GROUPS = []

# Validasi agar tidak error saat start
if not all([API_ID, API_HASH, BOT_TOKEN, OWNER_ID]):
    raise ValueError("❌ API_ID, API_HASH, BOT_TOKEN, dan OWNER_ID harus ada di .env")

print(f"✅ Config loaded: BOT={SESSION_NAME}, OWNER_ID={OWNER_ID}, TARGET='{TARGET_TITLE}'")