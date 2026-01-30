import os
import secrets
from pathlib import Path

def secure_wipe(filepath: str, passes: int = 3):
    """Sobreescribe un archivo con datos aleatorios antes de borrarlo"""
    if not os.path.exists(filepath):
        return False
    
    file_size = os.path.getsize(filepath)
    with open(filepath, "ba+", buffering=0) as f:
        for _ in range(passes):
            f.seek(0)
            f.write(secrets.token_bytes(file_size))
            os.fsync(f.fileno())
    
    os.remove(filepath)
    return True

def get_all_files(directory: str):
    """Obtiene todos los archivos en un directorio de forma recursiva"""
    path = Path(directory)
    return [str(f) for f in path.rglob("*") if f.is_file()]


def secure_shred(filepath: str, passes: int = 7):
    """
    Eliminación segura nivel DoD 5220.22-M (o superior).
    Realiza múltiples pasadas con diferentes patrones.
    """
    if not os.path.exists(filepath):
        return False
    
    file_size = os.path.getsize(filepath)
    patterns = [b'\x00', b'\xFF', b'\x55', b'\xAA'] # Patrones básicos
    
    with open(filepath, "ba+", buffering=0) as f:
        for i in range(passes):
            f.seek(0)
            pattern = patterns[i % len(patterns)] * (file_size // len(patterns[0]) + 1)
            f.write(pattern[:file_size])
            os.fsync(f.fileno())
            
        # Pasa final con datos aleatorios
        f.seek(0)
        f.write(secrets.token_bytes(file_size))
        os.fsync(f.fileno())
    
    # Renombrar archivo varias veces antes de borrar para romper metadatos
    parent = Path(filepath).parent
    for _ in range(3):
        new_name = parent / secrets.token_hex(8)
        try:
            os.rename(filepath, new_name)
            filepath = new_name
        except OSError:
            pass # Si falla el renombrado, seguimos
            
    os.remove(filepath)
    return True
