import os
import pytest
from cryptography.fernet import Fernet
from project.encryption.key_manager import KeyManager
from project.encryption.encryptor import encrypt_file
from project.encryption.decryptor import decrypt_file

# Helper to clean up files
@pytest.fixture
def clean_files():
    yield
    if os.path.exists("test_file.txt"):
        os.remove("test_file.txt")
    if os.path.exists("test_file.txt.enc"):
        os.remove("test_file.txt.enc")
    if os.path.exists("master.key.enc"):
        os.remove("master.key.enc")

def test_key_generation():
    km = KeyManager()
    key = km.generate_key()
    assert len(key) > 0
    # Fernet keys are 32 url-safe base64-encoded bytes
    assert len(key) == 44 

def test_file_encryption_decryption(clean_files):
    # Setup
    km = KeyManager()
    key = km.generate_key()
    
    original_content = b"Secret Data"
    with open("test_file.txt", "wb") as f:
        f.write(original_content)
        
    # Encrypt
    encrypt_file("test_file.txt", key)
    
    assert not os.path.exists("test_file.txt")
    assert os.path.exists("test_file.txt.enc")
    
    # Decrypt
    decrypt_file("test_file.txt.enc", key)
    
    assert os.path.exists("test_file.txt")
    
    with open("test_file.txt", "rb") as f:
        decrypted_content = f.read()
        
    assert decrypted_content == original_content

def test_key_file_storage(clean_files):
    km = KeyManager()
    key = km.generate_key()
    password = "strongpassword"
    
    km.store_key_file(key, password)
    assert os.path.exists("master.key.enc")
    
    loaded_key = km.load_key_file(password)
    assert loaded_key == key
    
    # Test wrong password
    wrong_key = km.load_key_file("wrongpassword")
    assert wrong_key is None
