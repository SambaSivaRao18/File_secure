import os
import secrets
from flask import Flask, render_template, request, send_file, jsonify, after_this_request
from werkzeug.utils import secure_filename
from project.encryption.key_manager import KeyManager
from project.encryption.secure_delete import secure_wipe
from cryptography.fernet import Fernet

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 * 1024 # 16GB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

key_manager = KeyManager()

def get_key():
    # Try to get key from any available source
    try:
        key = key_manager.get_key(source='keyring')
        if key: return key
    except: pass
    
    try:
        key = key_manager.get_key(source='env')
        if key: return key
    except: pass
    
    # For file storage, we'd need a password. 
    # For simplicity in this web demo, we'll focus on Keyring/Env or handle file later.
    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/key/status')
def key_status():
    status = {
        'keyring': False,
        'env': False,
        'file': False
    }
    
    if key_manager.get_key_keyring():
        status['keyring'] = True
    if key_manager.get_key_env():
        status['env'] = True
    if os.path.exists(key_manager.KEY_FILE_NAME if hasattr(key_manager, 'KEY_FILE_NAME') else 'master.key.enc'):
         status['file'] = True
         
    return jsonify(status)

@app.route('/api/key/generate', methods=['POST'])
def generate_key():
    try:
        key = key_manager.generate_key()
        key_manager.store_key_keyring(key)
        return jsonify({'success': True, 'message': 'Key generated and stored in OS Keyring.'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/encrypt', methods=['POST'])
def encrypt_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    key = get_key()
    if not key:
        return jsonify({'error': 'No encryption key found. Please generate one first.'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    try:
        f = Fernet(key)
        with open(filepath, 'rb') as original_file:
            original_data = original_file.read()
        
        encrypted_data = f.encrypt(original_data)
        
        enc_filename = filename + '.enc'
        enc_filepath = os.path.join(app.config['UPLOAD_FOLDER'], enc_filename)
        
        with open(enc_filepath, 'wb') as encrypted_file:
            encrypted_file.write(encrypted_data)
            
        # Secure wipe original uploaded file
        secure_wipe(filepath)
        
        @after_this_request
        def remove_file(response):
            try:
                os.remove(enc_filepath)
            except Exception as error:
                app.logger.error("Error removing or closing downloaded file handle", error)
            return response

        return send_file(enc_filepath, as_attachment=True, download_name=enc_filename)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/decrypt', methods=['POST'])
def decrypt_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    key = get_key()
    if not key:
        return jsonify({'error': 'No encryption key found. Please generate one first.'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    try:
        f = Fernet(key)
        with open(filepath, 'rb') as encrypted_file:
            encrypted_data = encrypted_file.read()
        
        decrypted_data = f.decrypt(encrypted_data)
        
        # Remove .enc extension if present
        if filename.endswith('.enc'):
            dec_filename = filename[:-4]
        else:
            dec_filename = 'decrypted_' + filename
            
        dec_filepath = os.path.join(app.config['UPLOAD_FOLDER'], dec_filename)
        
        with open(dec_filepath, 'wb') as decrypted_file:
            decrypted_file.write(decrypted_data)
            
        # Secure wipe uploaded encrypted file (optional, but good practice to clean up)
        os.remove(filepath)
        
        @after_this_request
        def remove_file(response):
            try:
                os.remove(dec_filepath)
            except Exception as error:
                app.logger.error("Error removing or closing downloaded file handle", error)
            return response

        return send_file(dec_filepath, as_attachment=True, download_name=dec_filename)
        
    except Exception as e:
        return jsonify({'error': 'Decryption failed. Wrong key or corrupted file.'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
