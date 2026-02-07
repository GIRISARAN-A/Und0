


# `undo` — Secure Delete with Encrypted Backup (Linux)

![Typing SVG](https://readme-typing-svg.demolab.com?color=A9A9A9&lines=Und0:+Secure+Delete+Tool;Backup+Encryption...;Backup+Compression...;Folder+Recovery...)
<p align="center">
  <img src="images/Und0.jpg" width="60%" alt="Demo Image"></p>

`Undo` is a lightweight CLI tool that safely deletes files and folders by creating an *encrypted backup* before deletion.  
It allows you to restore deleted data using a password, view deletion history, and permanently wipe backups when needed.

#### Instead of permanently removing data immediately, this tool:

[✤] Encrypts the file/folder  
[✤] Stores it in a hidden backup directory  
[✤] Maintains a deletion history  
[✤] Allows password-protected restore  
[✤] Supports permanent wipe when needed  

##  Features

- 🔒 AES encryption using Fernet (password-based)
- 📁 Works for both files and folders
- 🗂 Automatic backup before delete
- 🔄 Restore last or specific deleted item
- 📜 Deletion history with timestamps
- ❌ Delete individual backups
- 💣 Wipe all backups permanently
- 🔐 Password protected restore

## ⚙️ Requirements

- Linux OS  
- Python 3.7+
- Python packages:

```bash
pip install -r requirements.txt
```
## 🚀 Installation
Follow these steps to install undo:
### 1️⃣ Clone the Repository
```bash
git clone https://github.com/GIRISARAN-A/Und0.git
```
```bash
cd Und0
```
### 2️⃣ Install tool
Make the installer executable:
```bash
chmod +x install.sh
./install.sh
```
### 3️⃣ Check
```bash
undo --help
undo --version 
```
>check wether the tool is working properly
---

### Backup Location

All encrypted backups and logs are stored in:
```bash
~/.sdelete_backup/
```
#### Files inside:
Encrypted backups (*.enc)
logs.json → deletion history

## Usage
```bash
    # Delete file or folder safely:   
         undo <path>    
    # Show deletion history:        
         undo --history    
    # Restore last deleted item:        
         undo --restore    
    # Restore specific item using index:        
         undo --restore <index>    
    # Delete backup explicitly:        
         undo --del <index>    
    # Delete whole backup        
         undo --wipe 
 ```
## Flags
```bash
--restore , -r        # restore last deleted
--restore , -ri       # restore specific backup from history            
--history , -hi       # show deletion history    
--del , -d            # delete backup from history    
--wipe , -w           # delete all backups permanently
--version ,-v         # show version
```

## 🗂 Supported Files

- Supports *all file types* (text, images, binaries, archives, etc.)
-  Directories are automatically compressed into a ZIP before encryption  
- No strict size limit, but large folders may take longer to encrypt and restore

## Demo

<p align="left">
  <img src="images/demo.gif" width="67%">
</p>

>  This tool is designed to be simple, lightweight, and easy to use. 

