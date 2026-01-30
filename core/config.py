import os
from pathlib import Path

# Configuración de directorios
KEYS_DIR = Path("keys")
PRIVATE_KEYS_DIR = KEYS_DIR / "private"
PUBLIC_KEYS_DIR = KEYS_DIR / "public"
ENCRYPTED_DIR = Path("encrypted")
DECRYPTED_DIR = Path("decrypted")

def setup_directories():
    """Configura directorios necesarios de forma eficiente"""
    dirs = [PRIVATE_KEYS_DIR, PUBLIC_KEYS_DIR, ENCRYPTED_DIR, DECRYPTED_DIR]
    for folder in dirs:
        folder.mkdir(parents=True, exist_ok=True)
