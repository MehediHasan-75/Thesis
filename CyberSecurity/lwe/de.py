# example_decompress.py
from main_ultra import compress_image_maximum, read_image_as_pixels
from decompressor import decompress_and_save_image, verify_decompression
from PIL import Image
import json
import pickle


def compress_and_store(image_path):
    """Compress image and save metadata."""
    pixels = read_image_as_pixels(image_path)
    img = Image.open(image_path).convert('L')
    width, height = img.size
    
    result = compress_image_maximum(pixels)
    
    metadata = {
        'original_path': image_path,
        'width': width,
        'height': height,
        'method': result['method'],
        'original_bits': len(pixels) * 8,
        'compressed_bits': result['bits'],
        'compression_ratio': result['ratio']
    }
    
    return result, metadata, pixels


def decompress_and_verify(result, metadata, original_path, output_path):
    """Decompress and verify."""
    decompress_and_save_image(
        result['compressed'],
        metadata['method'],
        metadata['width'],
        metadata['height'],
        output_path
    )
    
    # Verify
    verification = verify_decompression(original_path, output_path)
    return verification


# Main workflow
if __name__ == "__main__":
    print("Step 1: Compress image")
    result, metadata, pixels = compress_and_store("image_data/image1.png")
    
    print(f"\nCompression Summary:")
    print(f"  Method: {metadata['method']}")
    print(f"  Original: {metadata['original_bits']} bits")
    print(f"  Compressed: {metadata['compressed_bits']} bits")
    print(f"  Ratio: {metadata['compression_ratio']:.2f}%")
    
    print("\nStep 2: Store compressed data and metadata")
    with open("compressed_image.pkl", "wb") as f:
        pickle.dump({'result': result, 'metadata': metadata}, f)
    print("  ✓ Saved to compressed_image.pkl")
    
    print("\nStep 3: Load and decompress")
    with open("compressed_image.pkl", "rb") as f:
        data = pickle.load(f)
    
    verification = decompress_and_verify(
        data['result'],
        data['metadata'],
        "image_data/image1.png",
        "reconstructed_image1.png"
    )
    
    print(f"\nVerification Result: {'✓ SUCCESS' if verification['success'] else '✗ FAILED'}")
