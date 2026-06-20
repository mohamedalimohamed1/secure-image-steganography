from Crypto.PublicKey import RSA
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Random import get_random_bytes
import os

class CryptoManager:
    """
    This class handles the Hybrid Encryption (AES + RSA).
    It manages key generation, encryption, and decryption.
    """

    def generate_keys(self, save_dir, password):
        """
        Generates RSA 2048-bit Key Pair.
        - Private Key: Saved encrypted with 'password'.
        - Public Key: Saved as clear text.
        """
        key = RSA.generate(2048)
        
        # 1. Export Private Key (Protected with password)
        # We use 'scryptAndAES128-CBC' which is a strong standard for key protection.
        private_key = key.export_key(
            passphrase=password, 
            pkcs=8, 
            protection="scryptAndAES128-CBC"
        )
        
        # 2. Export Public Key (Open for everyone)
        public_key = key.publickey().export_key()
        
        # 3. Save to files
        priv_path = os.path.join(save_dir, "private.pem")
        pub_path = os.path.join(save_dir, "public.pem")
        
        with open(priv_path, "wb") as f:
            f.write(private_key)
            
        with open(pub_path, "wb") as f:
            f.write(public_key)
            
        return priv_path, pub_path

    def encrypt_hybrid(self, plain_message, receiver_pub_key_path):
        """
        Encrypts a message using AES (for data) and RSA (for the AES key).
        Returns a single byte string containing everything needed to decrypt.
        """
        # --- PHASE 1: AES Encryption (Symmetric) ---
        # Generate a random 16-byte session key for AES
        session_key = get_random_bytes(16)
        
        # Encrypt the message using AES (EAX mode ensures integrity)
        cipher_aes = AES.new(session_key, AES.MODE_EAX)
        ciphertext, tag = cipher_aes.encrypt_and_digest(plain_message.encode("utf-8"))
        
        # --- PHASE 2: RSA Encryption (Asymmetric) ---
        # Encrypt the AES 'session_key' with the Receiver's Public Key
        recipient_key = RSA.import_key(open(receiver_pub_key_path).read())
        cipher_rsa = PKCS1_OAEP.new(recipient_key)
        enc_session_key = cipher_rsa.encrypt(session_key)
        
        # --- PHASE 3: Packing the Payload ---
        # Structure: [RSA-Encrypted Key (256 bytes)] + [AES Nonce (16 bytes)] + [AES Tag (16 bytes)] + [Ciphertext (Variable)]
        # Why 256 bytes? Because RSA 2048-bit keys always produce 256-byte output.
        payload = enc_session_key + cipher_aes.nonce + tag + ciphertext
        
        return payload

    def decrypt_hybrid(self, payload, private_key_path, password):
        """
        Unpacks the payload and decrypts the message.
        """
        # RSA 2048 produced a 256-byte encrypted key.
        # AES EAX mode standard nonce is 16 bytes, tag is 16 bytes.
        
        # 1. Slice the data based on fixed lengths
        enc_session_key = payload[0:256]
        nonce = payload[256:272]
        tag = payload[272:288]
        ciphertext = payload[288:]

        # 2. Decrypt the AES Session Key using RSA Private Key
        # We need the user's password to unlock the private key file first.
        private_key = RSA.import_key(open(private_key_path).read(), passphrase=password)
        cipher_rsa = PKCS1_OAEP.new(private_key)
        session_key = cipher_rsa.decrypt(enc_session_key)

        # 3. Decrypt the Message using the AES Session Key
        cipher_aes = AES.new(session_key, AES.MODE_EAX, nonce)
        data = cipher_aes.decrypt_and_verify(ciphertext, tag)
        
        return data.decode("utf-8")