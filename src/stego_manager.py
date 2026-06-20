from PIL import Image
import numpy as np
import struct

class StegoManager:
    """
    This class handles the Image Manipulation (LSB Steganography).
    It hides raw bytes into the Least Significant Bits of image pixels.
    """

    def embed(self, image_path, data_bytes, output_path):
        """
        Hides 'data_bytes' inside 'image_path' and saves to 'output_path'.
        """
        # 1. Load Image and Convert to Numpy Array
        img = Image.open(image_path)
        img = img.convert("RGB")
        pixels = np.array(img)
        
        # 2. Prepare the Payload
        # We prepend 4 bytes representing the content length (Integer)
        length_header = struct.pack('>I', len(data_bytes))
        full_payload = length_header + data_bytes
        
        # 3. Convert Payload to Bits (0s and 1s)
        # Example: Byte 'A' (65) -> '01000001'
        bits = ''.join(f'{byte:08b}' for byte in full_payload)
        
        # 4. Check Capacity
        total_pixels = pixels.size 
        if len(bits) > total_pixels:
            raise ValueError(f"Image not big enough! Need {len(bits)} pixels, but have {total_pixels}.")
            
        # 5. Embed Bits (LSB Substitution)
        flat_pixels = pixels.flatten() 
        
        for i in range(len(bits)):
            # Get the pixel value
            val = flat_pixels[i]
            # Get the bit we want to hide ('0' or '1')
            bit_to_hide = int(bits[i])
            
            # Logic:
            # - Clear the last bit using AND 254 (11111110)
            # - Add our bit using OR
            flat_pixels[i] = (val & 254) | bit_to_hide
            
        # 6. Reconstruct and Save Image
        new_pixels = flat_pixels.reshape(pixels.shape)
        result_img = Image.fromarray(new_pixels.astype('uint8'), 'RGB')
        result_img.save(output_path, "PNG")
        return True

    def extract(self, stego_image_path):
        """
        Reads the LSBs of the image to recover the hidden bytes.
        """
        img = Image.open(stego_image_path)
        img = img.convert("RGB")
        pixels = np.array(img)
        flat_pixels = pixels.flatten()
        
        # 1. Read the Header (First 32 bits = 4 Bytes)
        # We need to find out how long the message is.
        header_bits = ""
        for i in range(32):
            val = flat_pixels[i]
            header_bits += str(val & 1) # Read the last bit
            
        # Convert bits to Integer
        header_bytes = int(header_bits, 2).to_bytes(4, byteorder='big')
        data_length = struct.unpack('>I', header_bytes)[0]
        
        # 2. Read the Body
        # We need to read (data_length * 8) more bits.
        total_bits_to_read = 32 + (data_length * 8)
        
        if total_bits_to_read > len(flat_pixels):
             raise ValueError("Corrupted data or wrong image format.")

        data_bits = ""
        # Start loop from index 32
        for i in range(32, total_bits_to_read):
            val = flat_pixels[i]
            data_bits += str(val & 1)
            
        # 3. Convert Bits back to Bytes
        # Split string into 8-char chunks
        extracted_bytes = bytearray()
        for i in range(0, len(data_bits), 8):
            byte_chunk = data_bits[i:i+8]
            extracted_bytes.append(int(byte_chunk, 2))
            
        return bytes(extracted_bytes)