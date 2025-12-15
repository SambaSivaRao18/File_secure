import os
import base64
import keyring
import getpass
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend

SERVICE_NAME = "FileEncryptionSystem"
USERNAME = "master_key"
ENV_VAR_NAME = "FILE_ENCRYPTION_KEY"
KEY_FILE_NAME = "master.key.enc"

class KeyManager:
    def __init__(self):
        pass

    def generate_key(self):
        """Generates a new Fernet key."""
        return Fernet.generate_key()

    def store_key_keyring(self, key):
        """Stores the key in the OS keyring."""
        key_str = key.decode('utf-8')
        keyring.set_password(SERVICE_NAME, USERNAME, key_str)

    def get_key_keyring(self):
        """Retrieves the key from the OS keyring."""
        key_str = keyring.get_password(SERVICE_NAME, USERNAME)
        if key_str:
            return key_str.encode('utf-8')
        return None

    def store_key_env(self, key):
        """
        Helper to print instructions for setting the environment variable.
        Does NOT set it permanently as that's shell-dependent.
        """
        key_str = key.decode('utf-8')
        print(f"\n[INFO] To use Environment Variable storage, set the following:")
        if os.name == 'nt':  # Windows
            print(f"setx {ENV_VAR_NAME} \"{key_str}\"")
            print(f"$env:{ENV_VAR_NAME} = \"{key_str}\"  # PowerShell session")
        else:  # Linux/Mac
            print(f"export {ENV_VAR_NAME}=\"{key_str}\"")
        return key_str

    def get_key_env(self):
        """Retrieves the key from the environment variable."""
        key_str = os.environ.get(ENV_VAR_NAME)
        if key_str:
            return key_str.encode('utf-8')
        return None

    def store_key_file(self, key, password):
        """
        Encrypts the key using a password-derived key (PBKDF2) and saves to file.
        """
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key_encryption_key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        f = Fernet(key_encryption_key)
        encrypted_key = f.encrypt(key)

        with open(KEY_FILE_NAME, 'wb') as file:
            file.write(salt + encrypted_key) # Store salt + encrypted key

    def load_key_file(self, password):
        """
        Loads and decrypts the key from the file using the password.
        """
        if not os.path.exists(KEY_FILE_NAME):
            return None

        with open(KEY_FILE_NAME, 'rb') as file:
            data = file.read()

        salt = data[:16]
        encrypted_key = data[16:]

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key_encryption_key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        f = Fernet(key_encryption_key)
        
        try:
            key = f.decrypt(encrypted_key)
            return key
        except Exception:
            print("Invalid password or corrupted key file.")
            return None

    def get_key(self, source='keyring', password=None):
        """
        Unified method to get key from specified source.
        """
        if source == 'keyring':
            return self.get_key_keyring()
        elif source == 'env':
            return self.get_key_env()
        elif source == 'file':
            if not password:
                raise ValueError("Password required for file key storage.")
            return self.load_key_file(password)
        else:
            raise ValueError("Invalid key source.")
