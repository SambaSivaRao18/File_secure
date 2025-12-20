# Secure File Encryption Web App

A secure, browser-based application for encrypting and decrypting files using AES-256 (Fernet).

## Features

- **Web Interface**: Easy-to-use browser-based UI.
- **Strong Encryption**: Protects files with AES-256 encryption.
- **Secure Key Management**: Supports generating keys stored in your OS Keyring, Environment Variables, or Encrypted Files.
- **Secure Wipe**: Automatically wipes original files after encryption to prevent data recovery.

## Installation

1.  **Clone the repository** (if you haven't already).
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Start the Web Server**:
    ```bash
    python app.py
    ```
2.  **Open the Web Interface**:
    Open your browser and navigate to: [http://127.0.0.1:5000](http://127.0.0.1:5000)

3.  **Using the App**:
    - **Generate Key**: First, go to the "Generate Key" section to create your master encryption key.
    - **Encrypt**: Upload a file to encrypt it. The original will be securely wiped.
    - **Decrypt**: Upload an encrypted (`.enc`) file to restore it.
