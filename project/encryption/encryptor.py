import os
from cryptography.fernet import Fernet
from .secure_delete import secure_wipe

def encrypt_file(file_path, key):
    """
    Encrypts a file using Fernet (AES-256) and securely deletes the original.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    f = Fernet(key)

    try:
        with open(file_path, "rb") as file:
            file_data = file.read()

        encrypted_data = f.encrypt(file_data)
        
        # Output file name: <original>.enc
        output_path = f"{file_path}.enc"
        
        with open(output_path, "wb") as file:
            file.write(encrypted_data)
        
        print(f"[ENCRYPT] Encrypted {file_path} -> {output_path}")
        
        # Securely delete original
        secure_wipe(file_path)
        
        return output_path

    except Exception as e:
        print(f"Encryption failed: {e}")
        # Clean up partial file if needed? 
        # For now, we assume if write failed, we don't delete original.
        raise e
