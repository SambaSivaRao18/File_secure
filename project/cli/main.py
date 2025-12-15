import click
import os
import sys
from project.encryption.key_manager import KeyManager
from project.encryption.encryptor import encrypt_file
from project.encryption.decryptor import decrypt_file
from project.encryption.secure_delete import secure_wipe

@click.group()
def cli():
    """AES-256 Secure File Encryption System"""
    pass

@cli.command()
@click.option('--storage', type=click.Choice(['keyring', 'env', 'file']), default='keyring', help='Key storage method')
def generate_key(storage):
    """Generate a new encryption key."""
    km = KeyManager()
    key = km.generate_key()
    
    if storage == 'keyring':
        km.store_key_keyring(key)
        click.echo("Key generated and stored in OS Keyring.")
    elif storage == 'env':
        km.store_key_env(key)
        click.echo("Key generated. Follow instructions above to set Env Var.")
    elif storage == 'file':
        password = click.prompt("Enter a password to encrypt the key file", hide_input=True, confirmation_prompt=True)
        km.store_key_file(key, password)
        click.echo("Key generated and stored in encrypted file.")

@cli.command()
@click.argument('file_path')
@click.option('--storage', type=click.Choice(['keyring', 'env', 'file']), default='keyring', help='Key storage method')
def encrypt(file_path, storage):
    """Encrypt a file."""
    km = KeyManager()
    key = None
    
    try:
        if storage == 'file':
            password = click.prompt("Enter password for key file", hide_input=True)
            key = km.get_key(source=storage, password=password)
        else:
            key = km.get_key(source=storage)
            
        if not key:
            click.echo("Error: Key not found. Please generate one first.")
            return

        encrypt_file(file_path, key)
        click.echo(f"File encrypted successfully: {file_path}.enc")
        
    except Exception as e:
        click.echo(f"Error: {e}")

@cli.command()
@click.argument('file_path')
@click.option('--storage', type=click.Choice(['keyring', 'env', 'file']), default='keyring', help='Key storage method')
@click.option('--wipe', is_flag=True, help='Securely wipe the encrypted file after decryption')
def decrypt(file_path, storage, wipe):
    """Decrypt a file."""
    km = KeyManager()
    key = None
    
    try:
        if storage == 'file':
            password = click.prompt("Enter password for key file", hide_input=True)
            key = km.get_key(source=storage, password=password)
        else:
            key = km.get_key(source=storage)
            
        if not key:
            click.echo("Error: Key not found.")
            return

        decrypt_file(file_path, key, delete_encrypted=wipe)
        click.echo(f"File decrypted successfully.")
        
    except Exception as e:
        click.echo(f"Error: {e}")

@cli.command()
@click.argument('file_path')
def wipe(file_path):
    """Securely wipe a file."""
    if click.confirm(f"Are you sure you want to permanently delete {file_path}?"):
        secure_wipe(file_path)
        click.echo("File wiped.")

@cli.command()
def show_key_status():
    """Show status of keys in different storage methods."""
    km = KeyManager()
    
    # Check Keyring
    key_keyring = km.get_key_keyring()
    click.echo(f"OS Keyring: {'Found' if key_keyring else 'Not Found'}")
    
    # Check Env
    key_env = km.get_key_env()
    click.echo(f"Env Var: {'Found' if key_env else 'Not Found'}")
    
    # Check File
    if os.path.exists("master.key.enc"):
        click.echo("Key File: Found (Encrypted)")
    else:
        click.echo("Key File: Not Found")

if __name__ == '__main__':
    cli()
