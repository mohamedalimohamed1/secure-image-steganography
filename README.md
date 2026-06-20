# Secure Image Steganography

## Overview

Secure Image Steganography is a Python desktop application that combines cryptography and image steganography. It allows users to encrypt messages, hide encrypted payloads inside images, and later extract and decrypt those payloads through a graphical interface.

The project is intended as an educational and prototype-level cryptography application. It should be reviewed carefully before any real-world sensitive use.

## Features

- Hybrid message encryption and decryption workflow
- RSA key generation and key-based message protection
- AES-based encrypted payload handling
- Image steganography for embedding encrypted data into images
- Payload extraction from stego images
- Desktop GUI for key generation, encryption, embedding, extraction, and decryption workflows

## How It Works

The application follows this general workflow:

1. RSA keys are generated or loaded locally.
2. A message is encrypted using a hybrid encryption process.
3. The encrypted payload is embedded into an image.
4. The receiver extracts the payload from the image.
5. The encrypted message is decrypted with the required key/password flow.

Private keys, passwords, encrypted outputs, decrypted outputs, and stego images should remain local and should not be published.

## Technologies Used

- Python
- PyCryptodome
- Pillow
- CustomTkinter
- Tkinter
- NumPy

## Project Structure

```text
secure-image-steganography/
├── main.py
├── src/
│   ├── __init__.py
│   ├── crypto_manager.py
│   ├── stego_manager.py
│   └── ui_app.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the desktop application:

```bash
python main.py
```

Use the GUI to select files and images, generate or load keys, encrypt messages, embed encrypted payloads into images, extract payloads, and decrypt messages.

Generate or load keys only in the local environment. Do not publish real keys, encrypted files, decrypted files, or user media.

## Security Notes

- Private keys must remain private.
- Passwords should not be hardcoded or committed.
- Generated keys, encrypted files, decrypted files, and stego output images should remain local.
- The application is not production-grade security software without formal review.
- Use test data when experimenting with the workflow.

## Files Not Included in the Repository

The following content should not be committed to GitHub:

```text
keys/
encrypted/
decrypted/
outputs/
image files
private/public key files
generated stego images
reports/documents
```

These files may contain private data, generated cryptographic material, user media, or local outputs.

## Limitations

- The project is a prototype and should not be treated as a complete secure communication system.
- Security depends on correct key handling, password handling, and local file management.
- The implementation should be reviewed before any sensitive or production use.
- Generated outputs are local artifacts and are not part of the public repository.

## Future Improvements

- Add a clearer user guide with safe demo data
- Add validation for supported image formats and payload sizes
- Improve error handling for missing or invalid keys
- Add automated checks for non-sensitive sample workflows
- Document safe key management practices in more detail
