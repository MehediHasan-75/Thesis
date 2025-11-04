# compression.py (extracted compression functions)
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from huffman import get_frequency_map, build_huffman_tree, generate_huffman_codes
import zlib


def read_image_as_pixels(image_path):
    """Read image and return pixel values."""
    img = Image.open(image_path).convert('L')
    pixels = np.array(img).flatten()
    return pixels.tolist()


# ============================================================================
# DPCM COMPRESSION
# ============================================================================

def apply_predictor_dpcm(pixels):
    """Apply DPCM with automatic predictor selection."""
    if len(pixels) < 3:
        return pixels, 'none'
    
    best_dpcm = None
    best_entropy = 1.0
    best_predictor = 'delta'
    
    # Predictor 1: Delta
    dpcm1 = [pixels[0]]
    for i in range(1, len(pixels)):
        diff = pixels[i] - pixels[i-1]
        diff = max(-128, min(127, diff))
        dpcm1.append(diff)
    
    entropy1 = len(set(dpcm1)) / len(dpcm1)
    if entropy1 < best_entropy:
        best_entropy = entropy1
        best_dpcm = dpcm1
        best_predictor = 'delta'
    
    # Predictor 2: Linear
    if len(pixels) >= 2:
        dpcm2 = [pixels[0], pixels[1]]
        for i in range(2, len(pixels)):
            pred = int(2 * pixels[i-1] - pixels[i-2])
            pred = np.clip(pred, 0, 255)
            diff = pixels[i] - pred
            diff = max(-128, min(127, diff))
            dpcm2.append(diff)
        
        entropy2 = len(set(dpcm2)) / len(dpcm2)
        if entropy2 < best_entropy:
            best_entropy = entropy2
            best_dpcm = dpcm2
            best_predictor = 'linear'
    
    # Predictor 3: Weighted
    if len(pixels) >= 2:
        dpcm3 = [pixels[0], pixels[1]]
        for i in range(2, len(pixels)):
            pred = int(0.75 * pixels[i-1] + 0.25 * pixels[i-2])
            pred = np.clip(pred, 0, 255)
            diff = pixels[i] - pred
            diff = max(-128, min(127, diff))
            dpcm3.append(diff)
        
        entropy3 = len(set(dpcm3)) / len(dpcm3)
        if entropy3 < best_entropy:
            best_entropy = entropy3
            best_dpcm = dpcm3
            best_predictor = 'weighted'
    
    return best_dpcm if best_dpcm is not None else pixels, best_predictor


# ============================================================================
# RLE COMPRESSION
# ============================================================================

def apply_hybrid_rle(pixels):
    """Apply Hybrid RLE."""
    if not pixels:
        return []
    
    rle_data = []
    i = 0
    
    while i < len(pixels):
        current_val = pixels[i]
        run_length = 1
        
        while i + run_length < len(pixels) and \
              pixels[i + run_length] == current_val and \
              run_length < 255:
            run_length += 1
        
        rle_data.append((current_val, run_length))
        i += run_length
    
    return rle_data


# ============================================================================
# GOLOMB ENCODING
# ============================================================================

def golomb_encode_rle(rle_data):
    """Encode RLE using Golomb coding."""
    if not rle_data:
        return "", 0
    
    encoded_bits = []
    
    for val, count in rle_data:
        encoded_bits.extend(format(val, '08b'))
        
        if count <= 3:
            encoded_bits.append('0')
            encoded_bits.extend(format(count-1, '02b'))
        elif count <= 15:
            encoded_bits.append('1')
            encoded_bits.append('0')
            encoded_bits.extend(format(count-4, '04b'))
        else:
            encoded_bits.append('1')
            encoded_bits.append('1')
            encoded_bits.extend(format(min(count, 255), '08b'))
    
    total_bits = len(''.join(encoded_bits))
    return ''.join(encoded_bits), total_bits


# ============================================================================
# HUFFMAN ENCODING
# ============================================================================

def huffman_with_context(rle_data):
    """Context-based Huffman encoding."""
    if not rle_data:
        return "", {}, 0
    
    short_runs = [(v, c) for v, c in rle_data if c <= 5]
    long_runs = [(v, c) for v, c in rle_data if c > 5]
    
    total_bits = 0
    code_map_combined = {}
    
    if short_runs:
        short_vals = [v for v, c in short_runs]
        freq_map = get_frequency_map(short_vals)
        root = build_huffman_tree(freq_map)
        code_map = generate_huffman_codes(root)
        
        encoded = ''.join(code_map.get(v, '0') for v in short_vals)
        total_bits += len(encoded) + len(code_map) * 8 + (len(short_runs) * 8)
        code_map_combined.update(code_map)
    
    if long_runs:
        long_vals = [v for v, c in long_runs]
        freq_map = get_frequency_map(long_vals)
        root = build_huffman_tree(freq_map)
        code_map = generate_huffman_codes(root)
        
        encoded = ''.join(code_map.get(v, '0') for v in long_vals)
        total_bits += len(encoded) + len(code_map) * 8 + (len(long_runs) * 8)
        code_map_combined.update(code_map)
    
    return "", code_map_combined, total_bits


# ============================================================================
# ZLIB COMPRESSION
# ============================================================================

def compress_with_zlib(pixels):
    """Compress with ZLIB."""
    if not pixels:
        return 0
    
    pixels_bytes = bytes([(p if isinstance(p, int) else int(p)) & 0xFF for p in pixels])
    
    try:
        compressed = zlib.compress(pixels_bytes, level=9)
        return len(compressed) * 8
    except:
        return float('inf')


# ============================================================================
# ANALYSIS AND COMPRESSION
# ============================================================================

def analyze_compression_potential(pixels):
    """Analyze image for best compression."""
    if not pixels:
        return 'uncompressed'
    
    unique_count = len(set(pixels))
    unique_ratio = unique_count / len(pixels)
    
    runs = 1
    for i in range(1, min(10000, len(pixels))):
        if pixels[i] != pixels[i-1]:
            runs += 1
    avg_run = len(pixels[:10000]) / runs
    
    diffs = [abs(pixels[i] - pixels[i-1]) for i in range(1, min(1000, len(pixels)))]
    avg_diff = np.mean(diffs) if diffs else 0
    
    if unique_ratio < 0.02:
        return 'rle_only'
    elif avg_run > 5 and avg_diff < 15:
        return 'dpcm_hybrid_rle_huffman'
    elif avg_diff < 8:
        return 'predictor_dpcm_hybrid_rle'
    elif unique_ratio > 0.8:
        return 'zlib'
    else:
        return 'adaptive'


# compression.py (FIXED VERSION - replace compress_image_maximum)

def compress_image_maximum(pixels):
    """Maximum optimization compression."""
    if not pixels:
        return {
            "original": 0,
            "compressed": 0,
            "method": "empty",
            "ratio": 0,
            "predictor": None,
            "data": None
        }
    
    original_bits = len(pixels) * 8
    results = []
    
    results.append({
        'bits': original_bits,
        'original': original_bits,  # ADD THIS
        'compressed': original_bits,  # ADD THIS
        'method': 'Uncompressed',
        'ratio': 0.0,
        'predictor': None,
        'data': pixels
    })
    
    strategy = analyze_compression_potential(pixels)
    
    try:
        # Strategy 1: Hybrid RLE only
        try:
            rle_hybrid = apply_hybrid_rle(pixels)
            rle_bits = len(rle_hybrid) * 16
            if rle_bits < original_bits:
                results.append({
                    'bits': rle_bits,
                    'original': original_bits,  # ADD THIS
                    'compressed': rle_bits,  # ADD THIS
                    'method': 'Hybrid RLE',
                    'ratio': ((original_bits - rle_bits) / original_bits * 100),
                    'predictor': None,
                    'data': rle_hybrid
                })
        except:
            pass
        
        # Strategy 2: DPCM + Hybrid RLE + Context Huffman
        if len(pixels) > 1000:
            try:
                dpcm_auto, predictor = apply_predictor_dpcm(pixels)
                rle_dpcm = apply_hybrid_rle(dpcm_auto)
                _, _, huffman_bits = huffman_with_context(rle_dpcm)
                if huffman_bits < original_bits:
                    results.append({
                        'bits': huffman_bits,
                        'original': original_bits,  # ADD THIS
                        'compressed': huffman_bits,  # ADD THIS
                        'method': 'Auto-DPCM + Hybrid RLE + Context Huffman',
                        'ratio': ((original_bits - huffman_bits) / original_bits * 100),
                        'predictor': predictor,
                        'data': rle_dpcm
                    })
            except:
                pass
        
        # Strategy 3: Golomb-encoded RLE
        try:
            rle_golomb = apply_hybrid_rle(pixels)
            _, golomb_bits = golomb_encode_rle(rle_golomb)
            if golomb_bits < original_bits:
                results.append({
                    'bits': golomb_bits,
                    'original': original_bits,  # ADD THIS
                    'compressed': golomb_bits,  # ADD THIS
                    'method': 'Hybrid RLE + Golomb',
                    'ratio': ((original_bits - golomb_bits) / original_bits * 100),
                    'predictor': None,
                    'data': rle_golomb
                })
        except:
            pass
        
        # Strategy 4: DPCM + Golomb
        if len(pixels) > 1000:
            try:
                dpcm_auto, predictor = apply_predictor_dpcm(pixels)
                rle_dpcm = apply_hybrid_rle(dpcm_auto)
                _, golomb_bits = golomb_encode_rle(rle_dpcm)
                if golomb_bits < original_bits:
                    results.append({
                        'bits': golomb_bits,
                        'original': original_bits,  # ADD THIS
                        'compressed': golomb_bits,  # ADD THIS
                        'method': 'Auto-DPCM + Hybrid RLE + Golomb',
                        'ratio': ((original_bits - golomb_bits) / original_bits * 100),
                        'predictor': predictor,
                        'data': rle_dpcm
                    })
            except:
                pass
        
        # Strategy 5: ZLIB
        if len(pixels) > 500:
            try:
                zlib_bits = compress_with_zlib(pixels)
                if zlib_bits < original_bits:
                    results.append({
                        'bits': zlib_bits,
                        'original': original_bits,  # ADD THIS
                        'compressed': zlib_bits,  # ADD THIS
                        'method': 'ZLIB (Deflate)',
                        'ratio': ((original_bits - zlib_bits) / original_bits * 100),
                        'predictor': None,
                        'data': pixels
                    })
            except:
                pass
    
    except Exception as e:
        print(f"Compression error: {e}")
    
    best = min(results, key=lambda x: x['bits'])
    return best
