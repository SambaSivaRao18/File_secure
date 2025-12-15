import os
from cryptography.fernet import Fernet, InvalidToken
from .secure_delete import secure_wipe

def decrypt_file(file_path, key, delete_encrypted=False):
    """
    Decrypts a .enc file and restores the original.
    Optionally deletes the .enc file after success.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.endswith(".enc"):
        raise ValueError("File does not appear to be encrypted (missing .enc extension)")

    f = Fernet(key)

    try:
        with open(file_path, "rb") as file:
            encrypted_data = file.read()

        decrypted_data = f.decrypt(encrypted_data)
        
        # Restore original filename (remove .enc)
        output_path = file_path[:-4]
        
        with open(output_path, "wb") as file:
            file.write(decrypted_data)
            
        print(f"[DECRYPT] Decrypted {file_path} -> {output_path}")

        if delete_encrypted:
            secure_wipe(file_path)
            
        return output_path

    except InvalidToken:
        print("Error: Invalid key or corrupted file.")
        raise
    except Exception as e:
        print(f"Decryption failed: {e}")
        raise e
