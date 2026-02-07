#!/usr/bin/env python3
import os
import shutil
import json
import getpass
import sys
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
from datetime import datetime
import tempfile
import zipfile
import random
import string
import time

# -------------------------------
# Config
# -------------------------------
HOME = os.path.expanduser("~")
BACKUP_DIR = os.path.join(HOME, ".sdelete_backup")
LOG_FILE = os.path.join(BACKUP_DIR, "logs.json")
os.makedirs(BACKUP_DIR, exist_ok=True)
APP_NAME = "undo"
APP_VERSION = "1.0.0"
AUTHOR = "GIRISARAN-A"
SALT = b"sdelete_salt12345"

# -------------------------------
# Key Derivation
# -------------------------------
def derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100_000
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))

# -------------------------------
# Encrypt / Decrypt
# -------------------------------
def encrypt_data(data: bytes, password: str) -> bytes:
    key = derive_key(password, SALT)
    f = Fernet(key)
    return f.encrypt(data)

def decrypt_data(data: bytes, password: str) -> bytes:
    key = derive_key(password, SALT)
    f = Fernet(key)
    return f.decrypt(data)

# -------------------------------
# Logging
# -------------------------------
def log_backup(orig_path: str, backup_file: str):
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            try:
                logs = json.load(f)
            except:
                logs = []
    logs.append({
        "path": os.path.abspath(orig_path),
        "backup": backup_file,
        "timestamp": str(datetime.now())
    })
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)

# -------------------------------
# Wipe all backups
# -------------------------------
def wipe_all_backups():
    if not os.path.exists(BACKUP_DIR):
        print("[-] No backup directory found")
        return

    confirm = input("[!] Are you sure you want to delete ALL backups? (yes/no): ")
    if confirm.lower() != "yes":
        print("[+] Wipe cancelled")
        return

    shutil.rmtree(BACKUP_DIR)
    os.makedirs(BACKUP_DIR, exist_ok=True)

    # Also clear log file if exists
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w") as f:
            json.dump([], f)

    print("[+] All backups wiped successfully")
# -------------------------------
# Backup
# -------------------------------
def backup_path(path: str, password: str) -> str:
    basename = os.path.basename(path.rstrip("/"))
    backup_file = os.path.join(BACKUP_DIR, f"{basename}_{int(datetime.now().timestamp())}.enc")

    if os.path.isdir(path):
        tmp_zip = os.path.join(tempfile.gettempdir(), f"{basename}.zip")
        abs_path = os.path.abspath(path)
        root_dir = os.path.dirname(abs_path) if os.path.dirname(abs_path) else "/"
        base_dir = os.path.basename(abs_path)

        shutil.make_archive(
            base_name=tmp_zip.replace(".zip",""),
            format='zip',
            root_dir=root_dir,
            base_dir=base_dir
        )

        with open(tmp_zip, "rb") as f:
            data = f.read()
        os.remove(tmp_zip)
    else:
        with open(path, "rb") as f:
            data = f.read()

    encrypted = encrypt_data(data, password)
    with open(backup_file, "wb") as f:
        f.write(encrypted)

    log_backup(path, backup_file)
    return backup_file

# -------------------------------
# Loading Animation
# -------------------------------
def loading_animation(action="ENCRYPTING BACKUP_DATA..."):
    COLOR = "\033[38;5;8m"
    RESET = "\033[0m"
    target_text = action
    chars = string.ascii_uppercase + string.digits + "!@#$%^&*"
    delay = 0.01
    current = [" "] * len(target_text)

    for i in range(len(target_text)):
        for _ in range(8):  # scramble cycles
            for j in range(i, len(target_text)):
                current[j] = random.choice(chars)
            display = "".join(current)
            sys.stdout.write(f"\r{COLOR}{display}{RESET}")
            sys.stdout.flush()
            time.sleep(delay)
        current[i] = target_text[i]

    print(f"\r{COLOR}{target_text}{RESET}")
    print(f"{COLOR}Operation Complete!{RESET}")

# -------------------------------
# Restore last
# -------------------------------
def restore_last(password: str):
    if not os.path.exists(LOG_FILE):
        print("No backups found")
        return
    with open(LOG_FILE, "r") as f:
        logs = json.load(f)
    if not logs:
        print("No backups to restore")
        return
    last = logs.pop()
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)
    restore_specific_backup(last, password)

# -------------------------------
# Restore specific by index
# -------------------------------
def restore_specific(index: int, password: str):
    if not os.path.exists(LOG_FILE):
        print("No backups found")
        return
    with open(LOG_FILE, "r") as f:
        logs = json.load(f)
    if not logs:
        print("No backups to restore")
        return
    if index < 1 or index > len(logs):
        print("Invalid index")
        return
    item = logs[index-1]
    restore_specific_backup(item, password)

# -------------------------------
# Core restore logic
# -------------------------------
def restore_specific_backup(item, password):
    backup_file = item["backup"]
    orig_path = item["path"]

    with open(backup_file, "rb") as f:
        enc_data = f.read()
    try:
        dec_data = decrypt_data(enc_data, password)
    except:
        print("Error: Wrong password or corrupted backup")
        return

    loading_animation("DECRYPTING BACKUP_DATA...")

    parent_dir = os.path.dirname(orig_path)
    os.makedirs(parent_dir, exist_ok=True)

    if backup_file.endswith(".zip.enc") or dec_data[:2] == b'PK':
        tmp_zip = os.path.join(tempfile.gettempdir(), "restore.zip")
        with open(tmp_zip, "wb") as f:
            f.write(dec_data)
        with zipfile.ZipFile(tmp_zip, 'r') as zip_ref:
            zip_ref.extractall(parent_dir)
        os.remove(tmp_zip)
        print(f"Restored folder: {orig_path} with all contents")
    else:
        with open(orig_path, "wb") as f:
            f.write(dec_data)
        print(f"Restored file: {orig_path}")

# -------------------------------
# Show History
# -------------------------------
def show_history():
    if not os.path.exists(LOG_FILE):
        print("No history found")
        return
    with open(LOG_FILE, "r") as f:
        logs = json.load(f)
    if not logs:
        print("No history")
        return
    for i, item in enumerate(logs, 1):
        print(f"{i}. {item['path']}  |  backup: {item['backup']}  |  deleted at: {item['timestamp']}")

# -------------------------------
# Delete file/folder
# -------------------------------
def delete_path(path: str):
    if not os.path.exists(path):
        print(f"File/folder does not exist: {path}")
        return
    password = getpass.getpass("Enter password to encrypt backup: ")
    backup_file = backup_path(path, password)

    loading_animation("ENCRYPTING BACKUP_DATA...")

    if os.path.isdir(path):
        shutil.rmtree(path)
    else:
        os.remove(path)

    print(f"Deleted: {path}")
    print(f"Backup created: {backup_file}")

# -------------------------------
# Delete specific backup permanently
# -------------------------------
def delete_backup(index: int):
    if not os.path.exists(LOG_FILE):
        print("No logs found")
        return
    with open(LOG_FILE, "r") as f:
        logs = json.load(f)
    if index < 1 or index > len(logs):
        print("Invalid index")
        return
    backup_file = logs[index-1]["backup"]
    path_name = logs[index-1]["path"]
    if os.path.exists(backup_file):
        os.remove(backup_file)
    logs.pop(index-1)
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)
    print(f"Deleted backup and log for {path_name}")

# -------------------------------
# Help
# -------------------------------
def show_help():
    print("""
Safely deletes files/folders by:
[:] Creating encrypted backup before delete
[:] Allowing password-protected restore
[:] Maintaining deletion history with date/time

OPTIONS:
    undo <path>            # delete safely with backup
    --restore , -r         # restore last deleted
    --restore , -ri        # restore specific backup from history
    --history , -hi        # show deletion history
    --del , -d             # delete backup from history
    --wipe , -W            # delete all backups permanently

USAGE:
    Delete file or folder safely:
        undo <path>
    Show deletion history:
        undo --history
    Restore last deleted item:
        undo --restore
    Restore specific item using index:
        undo --restore <index>
    Delete backup explicitly:
        undo --del <index>
    Delete whole backup
        undo --wipe or -w

NOTES:
• Always enter SAME password while restoring
• Backups are encrypted for safety
• Tool works on Linux
""")
def show_version():
    print(f"""
{APP_NAME}
Version : {APP_VERSION}
::::::::::::
""")
# -------------------------------
# CLI
# -------------------------------
def main():
    if len(sys.argv) < 2:
        print("Use -h or --help to see usage")
        return

    cmd = sys.argv[1].lower()

    # Help
    if cmd in ["-h", "--help"]:
        show_help()
        return
    elif cmd in ["--version", "-v"]:
        show_version()
        return
    # Restore last deleted
    elif cmd in ["--restore", "-r"]:
        if len(sys.argv) == 3:
            idx = int(sys.argv[2])
            password = getpass.getpass("Enter password to decrypt backup: ")
            restore_specific(idx, password)
        else:
            password = getpass.getpass("Enter password to decrypt backup: ")
            restore_last(password)

    # Restore specific by index using short flag
    elif cmd == "-ri":
        if len(sys.argv) < 3:
            print("Please specify index to restore")
            return
        idx = int(sys.argv[2])
        password = getpass.getpass("Enter password to decrypt backup: ")
        restore_specific(idx, password)

    # Show history
    elif cmd in ["--history", "-hi"]:
        show_history()

   # Wipe all backups
    elif cmd in ["--wipe", "-w"]:
         wipe_all_backups()

    # Delete backup by index
    elif cmd in ["--del", "-d"]:
        if len(sys.argv) < 3:
            print("Please specify index from history")
            return
        delete_backup(int(sys.argv[2]))

    # Default → delete file/folder
    else:
        delete_path(sys.argv[1])
if __name__ == "__main__":
    main()
