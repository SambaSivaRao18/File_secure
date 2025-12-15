# AES-256 Secure File Encryption & Key-Management System

A cross-platform, Python-based CLI tool for securely encrypting and decrypting files using AES-256 (Fernet).

## Features
- **Strong Encryption**: Uses AES-256 (Fernet) for all file types.
- **Secure Key Management**: Supports OS Keyring, Environment Variables, and Encrypted Key Files.
- **Secure Deletion**: Overwrites original files before deletion.
- **Cross-Platform**: Works on Windows, macOS, and Linux.

## Installation

1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the CLI using `python -m project.cli.main`.

### 1. Generate a Key
```bash
# Default (OS Keyring)
python -m project.cli.main generate-key

# Environment Variable
python -m project.cli.main generate-key --storage env

# Encrypted File (Password protected)
python -m project.cli.main generate-key --storage file
```

### 2. Encrypt a File
```bash
python -m project.cli.main encrypt path/to/file.txt
# Or specify storage
python -m project.cli.main encrypt path/to/file.txt --storage file
```
This will create `file.txt.enc` and securely delete `file.txt`.

### 3. Decrypt a File
```bash
python -m project.cli.main decrypt path/to/file.txt.enc
```
This will restore `file.txt`.

### 4. Wipe a File
```bash
python -m project.cli.main wipe path/to/sensitive_file.txt
```

## Testing
Run the test suite:
```bash
python -m pytest project/tests/test_encryption.py
```
