from pathlib import Path
from typing import Tuple

def hide_data_in_image(image_path: str, data_path: str, output_path: str = None) -> str:
    """Oculta un archivo dentro de una imagen PNG usando LSB"""
    try:
        from PIL import Image
    except ImportError:
        raise ImportError("Se requiere 'Pillow' para esteganografía. Instala con: pip install Pillow")

    img = Image.open(image_path)
    if img.mode != 'RGB' and img.mode != 'RGBA':
        img = img.convert('RGB')
    
    # Leer datos a ocultar
    with open(data_path, 'rb') as f:
        file_data = f.read()
    
    # Preparamos los datos: 4 bytes de tamaño + datos
    data_len = len(file_data)
    full_data = data_len.to_bytes(4, byteorder='big') + file_data
    
    # Convertir a bits
    bits = []
    for byte in full_data:
        for i in range(8):
            bits.append((byte >> (7 - i)) & 1)
            
    # Verificar capacidad
    width, height = img.size
    max_capacity = width * height * 3 # 3 canales por pixel
    
    if len(bits) > max_capacity:
        raise ValueError(f"La imagen es muy pequeña. Necesita {len(bits)} pixels/canales, tiene {max_capacity}.")
    
    # Inyectar bits
    pixels = list(img.getdata())
    new_pixels = []
    bit_idx = 0
    
    for pixel in pixels:
        if bit_idx < len(bits):
            r, g, b = pixel[:3]
            # Modificar LSB de cada canal si quedan bits
            if bit_idx < len(bits):
                r = (r & ~1) | bits[bit_idx]
                bit_idx += 1
            if bit_idx < len(bits):
                g = (g & ~1) | bits[bit_idx]
                bit_idx += 1
            if bit_idx < len(bits):
                b = (b & ~1) | bits[bit_idx]
                bit_idx += 1
            
            if len(pixel) == 4:
                new_pixels.append((r, g, b, pixel[3]))
            else:
                new_pixels.append((r, g, b))
        else:
            new_pixels.append(pixel)
            
    # Guardar nueva imagen
    if not output_path:
        output_path = f"stego_{Path(image_path).name}"
        
    new_img = Image.new(img.mode, img.size)
    new_img.putdata(new_pixels)
    new_img.save(output_path, "PNG")
    return output_path

def extract_data_from_image(image_path: str, output_path: str):
    """Extrae datos ocultos de una imagen PNG"""
    try:
        from PIL import Image
    except ImportError:
        raise ImportError("Se requiere 'Pillow' para esteganografía.")

    img = Image.open(image_path)
    pixels = list(img.getdata())
    
    bits = []
    for pixel in pixels:
        for channel in pixel[:3]:
            bits.append(channel & 1)
            
    # Reconstruir bytes
    bytes_data = []
    current_byte = 0
    for i, bit in enumerate(bits):
        current_byte = (current_byte << 1) | bit
        if (i + 1) % 8 == 0:
            bytes_data.append(current_byte)
            current_byte = 0
            
    # Leer longitud (primeros 4 bytes)
    data_len = int.from_bytes(bytes(bytes_data[:4]), byteorder='big')
    
    # Extraer contenido real
    file_content = bytes(bytes_data[4:4+data_len])
    
    with open(output_path, 'wb') as f:
        f.write(file_content)
