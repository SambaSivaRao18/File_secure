import os
import random

def secure_wipe(file_path, passes=1):
    """
    Overwrites the file with random bytes before deleting it.
    Note: On SSDs and journaled filesystems, this may not be 100% effective
    due to wear leveling and copy-on-write mechanisms.
    """
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return

    try:
        file_size = os.path.getsize(file_path)
        with open(file_path, "ba+") as f:
            for _ in range(passes):
                f.seek(0)
                f.write(os.urandom(file_size))
                f.flush()
                os.fsync(f.fileno())
        
        os.remove(file_path)
        print(f"[SECURE DELETE] Wiped and deleted: {file_path}")
    except Exception as e:
        print(f"Error wiping file {file_path}: {e}")
