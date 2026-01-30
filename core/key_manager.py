from pathlib import Path

class KeyManager:
    def __init__(self, keys_dir="keys"):
        self.keys_dir = Path(keys_dir)
        self.private_dir = self.keys_dir / "private"
        self.public_dir = self.keys_dir / "public"
        self.private_dir.mkdir(parents=True, exist_ok=True)
        self.public_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_rsa_keypair(self, key_size=4096, password=None):
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.hazmat.backends import default_backend
        
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=default_backend()
        )
        return private_key, private_key.public_key()
    
    def save_private_key(self, private_key, name, password):
        from cryptography.hazmat.primitives import serialization
        
        filename = self.private_dir / f"{name}_private.pem"
        encryption = serialization.BestAvailableEncryption(password.encode())
        pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=encryption
        )
        filename.write_bytes(pem)
        return str(filename)
    
    def save_public_key(self, public_key, name):
        from cryptography.hazmat.primitives import serialization
        
        filename = self.public_dir / f"{name}_public.pem"
        pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        filename.write_bytes(pem)
        return str(filename)
    
    def load_private_key(self, key_path, password):
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.backends import default_backend
        
        with open(key_path, 'rb') as f:
            return serialization.load_pem_private_key(
                f.read(),
                password=password.encode(),
                backend=default_backend()
            )
    
    def load_public_key(self, key_path):
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.backends import default_backend
        
        with open(key_path, 'rb') as f:
            return serialization.load_pem_public_key(
                f.read(),
                backend=default_backend()
            )