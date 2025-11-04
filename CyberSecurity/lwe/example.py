# example.py (FIXED VERSION)
from compression import compress_image_maximum, read_image_as_pixels
from decompressor import decompress_and_save, verify_decompression
from PIL import Image
import pickle


def main():
    image_path = "image_data/image1.png"
    output_path = "reconstructed_image1.png"
    compressed_file = "compressed_data.pkl"
    
    # Read image
    print("Reading image...")
    pixels = read_image_as_pixels(image_path)
    img = Image.open(image_path).convert('L')
    width, height = img.size
    print(f"Image size: {width}×{height} ({len(pixels)} pixels)")
    
    # Compress
    print(f"\nCompressing...")
    result = compress_image_maximum(pixels)
    
    print(f"\n{'='*60}")
    print(f"COMPRESSION RESULT")
    print(f"{'='*60}")
    print(f"Method: {result['method']}")
    print(f"Original size: {result['original']} bits ({result['original']/8/1024/1024:.2f} MB)")
    print(f"Compressed size: {result['compressed']} bits ({result['compressed']/8/1024/1024:.2f} MB)")
    print(f"Compression ratio: {result['ratio']:.2f}%")
    print(f"Savings: {result['original'] - result['compressed']} bits ({(result['original'] - result['compressed'])/8/1024/1024:.2f} MB)")
    print(f"{'='*60}")
    
    # Save compressed data
    print(f"\nSaving compressed data to {compressed_file}...")
    with open(compressed_file, "wb") as f:
        pickle.dump({
            'result': result,
            'width': width,
            'height': height,
            'original_path': image_path
        }, f)
    print(f"✓ Saved successfully")
    
    # Load and decompress
    print(f"\n{'='*60}")
    print(f"LOADING AND DECOMPRESSING")
    print(f"{'='*60}")
    print(f"Loading from {compressed_file}...")
    with open(compressed_file, "rb") as f:
        data = pickle.load(f)
    print(f"✓ Loaded successfully")
    
    decompress_and_save(data['result'], data['width'], data['height'], output_path)
    
    # Verify
    print(f"\n{'='*60}")
    print(f"VERIFICATION")
    print(f"{'='*60}")
    is_perfect = verify_decompression(image_path, output_path)
    
    print(f"\n{'='*60}")
    if is_perfect:
        print(f"✓✓✓ SUCCESS - LOSSLESS DECOMPRESSION ✓✓✓")
    else:
        print(f"✗✗✗ FAILED - DECOMPRESSION ERROR ✗✗✗")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
