# decompressor.py
import numpy as np
from PIL import Image
import zlib


class DecompressionError(Exception):
    pass


def decompress_dpcm_delta(dpcm_data):
    if not dpcm_data:
        return []
    pixels = [dpcm_data[0]]
    for i in range(1, len(dpcm_data)):
        next_pixel = pixels[-1] + dpcm_data[i]
        next_pixel = np.clip(int(next_pixel), 0, 255)
        pixels.append(next_pixel)
    return pixels


def decompress_dpcm_linear(dpcm_data):
    if len(dpcm_data) < 2:
        return dpcm_data
    pixels = [dpcm_data[0], dpcm_data[1]]
    for i in range(2, len(dpcm_data)):
        predicted = 2 * pixels[-1] - pixels[-2]
        predicted = np.clip(int(predicted), 0, 255)
        original = predicted + dpcm_data[i]
        original = np.clip(int(original), 0, 255)
        pixels.append(original)
    return pixels


def decompress_dpcm_weighted(dpcm_data):
    if len(dpcm_data) < 2:
        return dpcm_data
    pixels = [dpcm_data[0], dpcm_data[1]]
    for i in range(2, len(dpcm_data)):
        predicted = int(0.75 * pixels[-1] + 0.25 * pixels[-2])
        predicted = np.clip(predicted, 0, 255)
        original = predicted + dpcm_data[i]
        original = np.clip(int(original), 0, 255)
        pixels.append(original)
    return pixels


def decompress_dpcm(dpcm_data, predictor_type='auto'):
    """Decompress DPCM with specified predictor."""
    if predictor_type == 'delta':
        return decompress_dpcm_delta(dpcm_data)
    elif predictor_type == 'linear':
        return decompress_dpcm_linear(dpcm_data)
    elif predictor_type == 'weighted':
        return decompress_dpcm_weighted(dpcm_data)
    elif predictor_type == 'auto':
        # Try all and pick smoothest
        results = []
        try:
            results.append(('delta', decompress_dpcm_delta(dpcm_data)))
        except:
            pass
        try:
            results.append(('linear', decompress_dpcm_linear(dpcm_data)))
        except:
            pass
        try:
            results.append(('weighted', decompress_dpcm_weighted(dpcm_data)))
        except:
            pass
        
        if results:
            best = min(results, key=lambda x: np.var(np.diff(x[1])))
            return best[1]
        return dpcm_data
    else:
        return dpcm_data


def decompress_hybrid_rle(rle_data):
    """Decompress Hybrid RLE."""
    if not rle_data:
        return []
    pixels = []
    for value, count in rle_data:
        pixels.extend([int(value)] * int(count))
    return pixels


def decompress_golomb_rle(encoded_string):
    """Decompress Golomb-encoded RLE."""
    if not encoded_string:
        return []
    
    pixels = []
    i = 0
    
    while i < len(encoded_string):
        if i + 8 > len(encoded_string):
            break
        
        value = int(encoded_string[i:i+8], 2)
        i += 8
        
        if i >= len(encoded_string):
            break
        
        if encoded_string[i] == '0':
            if i + 3 > len(encoded_string):
                break
            count = int(encoded_string[i+1:i+3], 2) + 1
            i += 3
        elif i + 1 < len(encoded_string) and encoded_string[i:i+2] == '10':
            if i + 6 > len(encoded_string):
                break
            count = int(encoded_string[i+2:i+6], 2) + 4
            i += 6
        elif i + 1 < len(encoded_string) and encoded_string[i:i+2] == '11':
            if i + 10 > len(encoded_string):
                break
            count = int(encoded_string[i+2:i+10], 2)
            if count == 0:
                count = 255
            i += 10
        else:
            break
        
        pixels.extend([value] * count)
    
    return pixels


def decompress_zlib(compressed_bytes):
    """Decompress ZLIB."""
    try:
        decompressed = zlib.decompress(compressed_bytes)
        return [int(b) for b in decompressed]
    except Exception as e:
        raise DecompressionError(f"ZLIB decompression failed: {e}")


def decompress_image_data(compressed_result, width, height):
    """
    Main decompression function.
    
    Args:
        compressed_result: Dictionary returned from compress_image_maximum()
        width: Original image width
        height: Original image height
        
    Returns:
        List of decompressed pixel values
    """
    method = compressed_result['method']
    data = compressed_result['data']
    predictor = compressed_result.get('predictor', None)
    
    print(f"Decompressing using: {method}")
    
    if method == 'Uncompressed':
        return data
    
    elif method == 'Hybrid RLE':
        return decompress_hybrid_rle(data)
    
    elif method == 'Hybrid RLE + Golomb':
        if isinstance(data, str):
            return decompress_golomb_rle(data)
        else:
            return decompress_hybrid_rle(data)
    
    elif 'DPCM' in method and 'Golomb' in method:
        rle_data = decompress_golomb_rle(data) if isinstance(data, str) else decompress_hybrid_rle(data)
        return decompress_dpcm(rle_data, predictor)
    
    elif 'DPCM' in method and 'Context Huffman' in method:
        rle_data = decompress_hybrid_rle(data)
        return decompress_dpcm(rle_data, predictor)
    
    elif method == 'ZLIB (Deflate)':
        compressed_bytes = bytes(data) if isinstance(data, (list, tuple)) else data
        return decompress_zlib(compressed_bytes)
    
    else:
        raise DecompressionError(f"Unknown method: {method}")


def reconstruct_image(pixels, width, height, output_path=None):
    """Reconstruct image from pixels."""
    pixels = [max(0, min(255, int(p))) for p in pixels]
    
    expected_size = width * height
    if len(pixels) != expected_size:
        print(f"Warning: Expected {expected_size} pixels, got {len(pixels)}")
        if len(pixels) < expected_size:
            pixels.extend([0] * (expected_size - len(pixels)))
        else:
            pixels = pixels[:expected_size]
    
    pixel_array = np.array(pixels, dtype=np.uint8).reshape((height, width))
    img = Image.fromarray(pixel_array, mode='L')
    
    if output_path:
        img.save(output_path)
        print(f"✓ Image saved to {output_path}")
    
    return img


def decompress_and_save(compressed_result, original_width, original_height, output_path):
    """Complete decompression pipeline."""
    try:
        print(f"\n{'='*60}")
        print(f"DECOMPRESSION")
        print(f"{'='*60}")
        
        pixels = decompress_image_data(compressed_result, original_width, original_height)
        print(f"✓ Decompressed {len(pixels)} pixels")
        
        img = reconstruct_image(pixels, original_width, original_height, output_path)
        
        print(f"{'='*60}")
        print(f"✓ DECOMPRESSION SUCCESSFUL")
        print(f"{'='*60}\n")
        
        return img
    
    except Exception as e:
        print(f"✗ Error: {e}")
        raise


def verify_decompression(original_image_path, reconstructed_image_path):
    """Verify decompression."""
    print(f"\nVerifying...")
    
    orig_img = Image.open(original_image_path).convert('L')
    recon_img = Image.open(reconstructed_image_path).convert('L')
    
    orig_array = np.array(orig_img)
    recon_array = np.array(recon_img)
    
    is_perfect = np.array_equal(orig_array, recon_array)
    
    if is_perfect:
        print(f"✓ Perfect lossless match!")
    else:
        mse = np.mean((orig_array - recon_array) ** 2)
        print(f"✗ Mismatch detected (MSE: {mse:.6f})")
    
    return is_perfect
