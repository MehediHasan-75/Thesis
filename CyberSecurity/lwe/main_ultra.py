# decompressor.py
import numpy as np
from PIL import Image
import zlib
from huffman import build_huffman_tree, generate_huffman_codes, get_frequency_map


class DecompressionError(Exception):
    """Custom exception for decompression errors."""
    pass


# ============================================================================
# DPCM DECOMPRESSION - REVERSE ALL 3 PREDICTOR TYPES
# ============================================================================

def decompress_dpcm_delta(dpcm_data):
    """
    Decompress Delta DPCM (current - previous).
    
    Args:
        dpcm_data: List of differences
        
    Returns:
        List of original pixel values
    """
    if not dpcm_data:
        return []
    
    pixels = [dpcm_data[0]]  # First value is original
    
    for i in range(1, len(dpcm_data)):
        # Reconstruct: current = previous + difference
        next_pixel = pixels[-1] + dpcm_data[i]
        next_pixel = np.clip(int(next_pixel), 0, 255)
        pixels.append(next_pixel)
    
    return pixels


def decompress_dpcm_linear(dpcm_data):
    """
    Decompress Linear Trend DPCM (2*prev - prev_prev predictor).
    """
    if len(dpcm_data) < 2:
        return dpcm_data
    
    pixels = [dpcm_data[0], dpcm_data[1]]
    
    for i in range(2, len(dpcm_data)):
        # Reconstruct prediction
        predicted = 2 * pixels[-1] - pixels[-2]
        predicted = np.clip(int(predicted), 0, 255)
        
        # Reconstruct original
        original = predicted + dpcm_data[i]
        original = np.clip(int(original), 0, 255)
        pixels.append(original)
    
    return pixels


def decompress_dpcm_weighted(dpcm_data):
    """
    Decompress Weighted Average DPCM (0.75*prev + 0.25*prev_prev predictor).
    """
    if len(dpcm_data) < 2:
        return dpcm_data
    
    pixels = [dpcm_data[0], dpcm_data[1]]
    
    for i in range(2, len(dpcm_data)):
        # Reconstruct prediction
        predicted = int(0.75 * pixels[-1] + 0.25 * pixels[-2])
        predicted = np.clip(predicted, 0, 255)
        
        # Reconstruct original
        original = predicted + dpcm_data[i]
        original = np.clip(int(original), 0, 255)
        pixels.append(original)
    
    return pixels


def auto_decompress_dpcm(dpcm_data):
    """
    Try all 3 DPCM decompression methods and return the most plausible.
    (In practice, you'd store which predictor was used)
    """
    results = []
    
    try:
        result1 = decompress_dpcm_delta(dpcm_data)
        results.append(('delta', result1))
    except:
        pass
    
    try:
        result2 = decompress_dpcm_linear(dpcm_data)
        results.append(('linear', result2))
    except:
        pass
    
    try:
        result3 = decompress_dpcm_weighted(dpcm_data)
        results.append(('weighted', result3))
    except:
        pass
    
    # Return the one with least variance (smoother = more likely correct)
    if results:
        best = min(results, key=lambda x: np.var(np.diff(x[1])))
        return best[1]
    
    return dpcm_data


# ============================================================================
# RLE DECOMPRESSION
# ============================================================================

def decompress_hybrid_rle(rle_data):
    """
    Decompress Hybrid RLE (value, count) tuples back to pixels.
    
    Args:
        rle_data: List of (value, count) tuples
        
    Returns:
        List of original pixel values
    """
    if not rle_data:
        return []
    
    pixels = []
    for value, count in rle_data:
        pixels.extend([int(value)] * int(count))
    
    return pixels


# ============================================================================
# HUFFMAN DECOMPRESSION
# ============================================================================

def decompress_huffman(encoded_string, huffman_code_map):
    """
    Decompress Huffman-encoded string.
    
    Args:
        encoded_string: Bit string of Huffman code
        huffman_code_map: Dict mapping symbols to codes
        
    Returns:
        List of original symbols
    """
    if not encoded_string or not huffman_code_map:
        return []
    
    # Create reverse map: code -> symbol
    reverse_map = {code: symbol for symbol, code in huffman_code_map.items()}
    
    symbols = []
    current_code = ""
    
    for bit in encoded_string:
        current_code += bit
        
        if current_code in reverse_map:
            symbols.append(reverse_map[current_code])
            current_code = ""
    
    if current_code:
        raise DecompressionError(f"Incomplete Huffman code: {current_code}")
    
    return symbols


# ============================================================================
# GOLOMB DECOMPRESSION
# ============================================================================

def decompress_golomb_rle(encoded_string):
    """
    Decompress Golomb-encoded RLE back to pixels.
    Reverses the encoding from golomb_encode_rle().
    
    Args:
        encoded_string: Golomb-encoded bit string
        
    Returns:
        List of original pixel values
    """
    if not encoded_string:
        return []
    
    pixels = []
    i = 0
    
    while i < len(encoded_string):
        # Read 8-bit value
        if i + 8 > len(encoded_string):
            break
        
        value = int(encoded_string[i:i+8], 2)
        i += 8
        
        # Read count based on prefix
        if i >= len(encoded_string):
            break
        
        if encoded_string[i] == '0':
            # Short run: 1 bit prefix + 2 bits count
            if i + 3 > len(encoded_string):
                break
            count = int(encoded_string[i+1:i+3], 2) + 1
            i += 3
        
        elif i + 1 < len(encoded_string) and encoded_string[i:i+2] == '10':
            # Medium run: 2 bits prefix + 4 bits count
            if i + 6 > len(encoded_string):
                break
            count = int(encoded_string[i+2:i+6], 2) + 4
            i += 6
        
        elif i + 1 < len(encoded_string) and encoded_string[i:i+2] == '11':
            # Long run: 2 bits prefix + 8 bits count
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


# ============================================================================
# ZLIB DECOMPRESSION
# ============================================================================

def decompress_zlib(compressed_bytes):
    """
    Decompress ZLIB-compressed data.
    
    Args:
        compressed_bytes: Compressed byte data
        
    Returns:
        List of pixel values
    """
    try:
        decompressed = zlib.decompress(compressed_bytes)
        return [int(b) for b in decompressed]
    except Exception as e:
        raise DecompressionError(f"ZLIB decompression failed: {e}")


# ============================================================================
# CONTEXT-BASED HUFFMAN DECOMPRESSION
# ============================================================================

def decompress_context_huffman_rle(rle_data):
    """
    For context Huffman, we need to know which runs are short vs long.
    This returns the RLE data as-is (context Huffman stores structure).
    """
    return decompress_hybrid_rle(rle_data)


# ============================================================================
# MAIN DECOMPRESSION PIPELINE
# ============================================================================

def decompress_image_data(
    compressed_data,
    method,
    width,
    height,
    huffman_map=None,
    predictor_type='auto'
):
    """
    Main decompression function handling all compression methods.
    
    Args:
        compressed_data: Compressed data (varies by method)
        method: Compression method name (from compression result)
        width: Original image width
        height: Original image height
        huffman_map: Huffman code map (if applicable)
        predictor_type: DPCM predictor type ('delta', 'linear', 'weighted', 'auto')
        
    Returns:
        List of decompressed pixel values
    """
    
    print(f"Decompressing with method: {method}")
    
    # ==================== UNCOMPRESSED ====================
    if method == 'Uncompressed':
        return compressed_data
    
    # ==================== HYBRID RLE ONLY ====================
    elif method == 'Hybrid RLE':
        return decompress_hybrid_rle(compressed_data)
    
    # ==================== HYBRID RLE + GOLOMB ====================
    elif method == 'Hybrid RLE + Golomb':
        if isinstance(compressed_data, str):
            return decompress_golomb_rle(compressed_data)
        else:
            return decompress_hybrid_rle(compressed_data)
    
    # ==================== AUTO-DPCM + HYBRID RLE + GOLOMB ====================
    elif method == 'Auto-DPCM + Hybrid RLE + Golomb':
        # Decompress Golomb to get RLE pairs
        if isinstance(compressed_data, str):
            rle_data = decompress_golomb_rle(compressed_data)
        else:
            rle_data = decompress_hybrid_rle(compressed_data)
        
        # Decompress DPCM
        if predictor_type == 'auto':
            pixels = auto_decompress_dpcm(rle_data)
        elif predictor_type == 'delta':
            pixels = decompress_dpcm_delta(rle_data)
        elif predictor_type == 'linear':
            pixels = decompress_dpcm_linear(rle_data)
        elif predictor_type == 'weighted':
            pixels = decompress_dpcm_weighted(rle_data)
        else:
            pixels = auto_decompress_dpcm(rle_data)
        
        return pixels
    
    # ==================== AUTO-DPCM + HYBRID RLE + CONTEXT HUFFMAN ====================
    elif method == 'Auto-DPCM + Hybrid RLE + Context Huffman':
        # For context Huffman, decompress as RLE first
        rle_data = decompress_context_huffman_rle(compressed_data)
        
        # Then decompress DPCM
        if predictor_type == 'auto':
            pixels = auto_decompress_dpcm(rle_data)
        elif predictor_type == 'delta':
            pixels = decompress_dpcm_delta(rle_data)
        elif predictor_type == 'linear':
            pixels = decompress_dpcm_linear(rle_data)
        elif predictor_type == 'weighted':
            pixels = decompress_dpcm_weighted(rle_data)
        else:
            pixels = auto_decompress_dpcm(rle_data)
        
        return pixels
    
    # ==================== ZLIB ====================
    elif method == 'ZLIB (Deflate)':
        if isinstance(compressed_data, bytes):
            return decompress_zlib(compressed_data)
        else:
            # If stored as string, convert to bytes first
            compressed_bytes = bytes(compressed_data)
            return decompress_zlib(compressed_bytes)
    
    else:
        raise DecompressionError(f"Unknown decompression method: {method}")


# ============================================================================
# IMAGE RECONSTRUCTION
# ============================================================================

def reconstruct_image(pixels, width, height, output_path=None):
    """
    Reconstruct PIL Image from pixel values.
    
    Args:
        pixels: List of pixel values (0-255)
        width: Image width
        height: Image height
        output_path: Optional path to save image
        
    Returns:
        PIL Image object
    """
    # Ensure valid pixel range
    pixels = [max(0, min(255, int(p))) for p in pixels]
    
    # Validate size
    expected_size = width * height
    if len(pixels) != expected_size:
        print(f"Warning: Expected {expected_size} pixels, got {len(pixels)}")
        if len(pixels) < expected_size:
            pixels.extend([0] * (expected_size - len(pixels)))
        else:
            pixels = pixels[:expected_size]
    
    # Reshape to 2D
    pixel_array = np.array(pixels, dtype=np.uint8).reshape((height, width))
    
    # Create PIL Image
    img = Image.fromarray(pixel_array, mode='L')
    
    # Save if path provided
    if output_path:
        img.save(output_path)
        print(f"✓ Image saved to {output_path}")
    
    return img


# ============================================================================
# FULL PIPELINE: DECOMPRESS AND SAVE
# ============================================================================

def decompress_and_save_image(
    compressed_data,
    method,
    original_width,
    original_height,
    output_path,
    huffman_map=None,
    predictor_type='auto'
):
    """
    Complete decompression pipeline.
    
    Args:
        compressed_data: Compressed data
        method: Compression method
        original_width: Original image width
        original_height: Original image height
        output_path: Where to save reconstructed image
        huffman_map: Huffman code map (if applicable)
        predictor_type: DPCM predictor type
        
    Returns:
        Reconstructed PIL Image
    """
    try:
        print(f"\n{'='*60}")
        print(f"DECOMPRESSION PIPELINE")
        print(f"{'='*60}")
        
        # Step 1: Decompress
        print(f"Step 1: Decompressing...")
        pixels = decompress_image_data(
            compressed_data,
            method,
            original_width,
            original_height,
            huffman_map,
            predictor_type
        )
        print(f"  ✓ Got {len(pixels)} pixels")
        
        # Step 2: Reconstruct image
        print(f"Step 2: Reconstructing image ({original_width}×{original_height})...")
        img = reconstruct_image(pixels, original_width, original_height, output_path)
        print(f"  ✓ Image reconstructed")
        
        print(f"{'='*60}")
        print(f"✓ DECOMPRESSION SUCCESSFUL!")
        print(f"{'='*60}\n")
        
        return img
    
    except Exception as e:
        print(f"✗ Decompression failed: {e}")
        raise


# ============================================================================
# VERIFICATION: COMPARE ORIGINAL AND RECONSTRUCTED
# ============================================================================

def verify_decompression(original_image_path, reconstructed_image_path):
    """
    Verify that decompression was lossless.
    
    Args:
        original_image_path: Path to original image
        reconstructed_image_path: Path to reconstructed image
        
    Returns:
        Dictionary with verification results
    """
    print(f"\nVerifying decompression...")
    
    orig_img = Image.open(original_image_path).convert('L')
    recon_img = Image.open(reconstructed_image_path).convert('L')
    
    orig_array = np.array(orig_img)
    recon_array = np.array(recon_img)
    
    # Check dimensions
    if orig_array.shape != recon_array.shape:
        return {
            'success': False,
            'reason': f'Dimension mismatch: {orig_array.shape} vs {recon_array.shape}'
        }
    
    # Calculate metrics
    is_perfect = np.array_equal(orig_array, recon_array)
    mse = np.mean((orig_array - recon_array) ** 2)
    mae = np.mean(np.abs(orig_array - recon_array))
    max_error = np.max(np.abs(orig_array - recon_array))
    
    result = {
        'success': is_perfect,
        'mse': mse,
        'mae': mae,
        'max_error': max_error,
        'reason': 'Perfect lossless match!' if is_perfect else 'Decompression error'
    }
    
    if is_perfect:
        print(f"✓ {result['reason']}")
    else:
        print(f"✗ {result['reason']}")
        print(f"  MSE: {mse:.6f}, MAE: {mae:.2f}, Max Error: {max_error}")
    
    return result
