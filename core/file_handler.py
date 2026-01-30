import os
from pathlib import Path
from typing import Dict, Optional, Callable

class CerberusFileHandler:
    def __init__(self, chunk_size=1024*1024):
        self.chunk_size = chunk_size
    
    def encrypt_file(self, input_path: str, output_path: str, public_key, 
                    progress_callback: Optional[Callable] = None) -> Dict:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        
        input_path = Path(input_path)
        file_size = input_path.stat().st_size
        
        xor_key = os.urandom(32)
        aes_key = os.urandom(32)
        iv = os.urandom(16)
        
        combined_key = xor_key + aes_key
        encrypted_key = public_key.encrypt(
            combined_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv))
        encryptor = cipher.encryptor()
        
        import base64
        import json
        with open(input_path, 'rb') as fin, open(output_path, 'wb') as fout:
            metadata = {
                'original_name': input_path.name,
                'file_size': file_size,
                'chunk_size': self.chunk_size,
                'encrypted_key': encrypted_key.hex(),
                'iv': iv.hex()
            }
            metadata_json = json.dumps(metadata).encode()
            fout.write(metadata_json + b'\n')
            
            bytes_processed = 0
            while chunk := fin.read(self.chunk_size):
                xored = bytes(a ^ b for a, b in zip(chunk, xor_key * (len(chunk)//32 + 1)))
                encrypted = encryptor.update(xored)
                rotated = bytes(((b << 3) | (b >> 5)) & 0xFF for b in encrypted)
                fout.write(rotated)
                bytes_processed += len(chunk)
                
                if progress_callback:
                    progress_callback(len(chunk))
            
            final = encryptor.finalize()
            rotated_final = bytes(((b << 3) | (b >> 5)) & 0xFF for b in final)
            fout.write(rotated_final)
            tag = encryptor.tag
            fout.write(tag)
        
        return {
            'encrypted_key': encrypted_key,
            'iv': iv,
            'tag': tag,
            'file_size': file_size
        }
    
    def decrypt_file(self, input_path: str, output_path: str, private_key,
                    progress_callback: Optional[Callable] = None) -> None:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        import base64
        import json

        with open(input_path, 'rb') as fin:
            metadata_line = fin.readline()
            metadata = json.loads(metadata_line.decode())
            
            encrypted_key = bytes.fromhex(metadata['encrypted_key'])
            iv = bytes.fromhex(metadata['iv'])
            
            combined_key = private_key.decrypt(
                encrypted_key,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            xor_key = combined_key[:32]
            aes_key = combined_key[32:]
            
            file_pos = fin.tell()
            fin.seek(0, 2)
            total_size = fin.tell()
            fin.seek(file_pos)
            
            tag_size = 16
            data_size = total_size - file_pos - tag_size
            
            with open(output_path, 'wb') as fout:
                cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv))
                decryptor = cipher.decryptor()
                
                remaining = data_size
                while remaining > 0:
                    chunk_size = min(self.chunk_size, remaining)
                    chunk = fin.read(chunk_size)
                    
                    derotated = bytes(((b >> 3) | (b << 5)) & 0xFF for b in chunk)
                    decrypted = decryptor.update(derotated)
                    unxored = bytes(a ^ b for a, b in zip(decrypted, xor_key * (len(decrypted)//32 + 1)))
                    fout.write(unxored)
                    remaining -= chunk_size
                    
                    if progress_callback:
                        progress_callback(chunk_size)
                
                tag = fin.read(tag_size)
                decryptor.finalize_with_tag(tag)