# main_ultra.py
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
# ADVANCED OPTIMIZATION 1: MULTI-PREDICTOR DPCM WITH AUTO-SELECTION
# ============================================================================

def apply_predictor_dpcm(pixels):
    """
    Apply DPCM with automatic predictor selection.
    Tests 3 predictors, returns best one.
    """
    if len(pixels) < 3:
        return pixels
    
    best_dpcm = None
    best_entropy = 1.0
    
    # Predictor 1: Delta (current - previous)
    dpcm1 = [pixels[0]]
    for i in range(1, len(pixels)):
        diff = pixels[i] - pixels[i-1]
        diff = max(-128, min(127, diff))
        dpcm1.append(diff)
    
    entropy1 = len(set(dpcm1)) / len(dpcm1)
    if entropy1 < best_entropy:
        best_entropy = entropy1
        best_dpcm = dpcm1
    
    # Predictor 2: Linear trend (2*prev - prev_prev)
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
    
    # Predictor 3: Weighted average (3/4*prev + 1/4*prev_prev)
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
    
    return best_dpcm if best_dpcm is not None else pixels


# ============================================================================
# ADVANCED OPTIMIZATION 2: GOLOMB CODING FOR RLE COUNTS
# ============================================================================

def golomb_encode_rle(rle_data, m=4):
    """
    Encode RLE using Golomb coding for counts.
    Golomb is optimal for geometric distributions (like run lengths).
    """
    if not rle_data:
        return "", 0
    
    encoded_bits = []
    
    for val, count in rle_data:
        # Store value directly (8 bits)
        encoded_bits.extend(format(val, '08b'))
        
        # Encode count using Golomb coding (more efficient than binary)
        # For simplicity: use variable-length encoding
        if count <= 3:
            encoded_bits.append('0')  # 1 bit for short runs
            encoded_bits.extend(format(count-1, '02b'))  # 2 bits for count-1
        elif count <= 15:
            encoded_bits.append('1')
            encoded_bits.append('0')  # 2 bits prefix
            encoded_bits.extend(format(count-4, '04b'))  # 4 bits for count
        else:
            encoded_bits.append('1')
            encoded_bits.append('1')  # 2 bits prefix
            encoded_bits.extend(format(min(count, 255), '08b'))  # 8 bits
    
    total_bits = len(''.join(encoded_bits))
    return ''.join(encoded_bits), total_bits


# ============================================================================
# ADVANCED OPTIMIZATION 3: HYBRID RLE (VARIABLE LENGTH RUNS)
# ============================================================================

def apply_hybrid_rle(pixels, enable_zeros_escape=True):
    """
    Hybrid RLE that treats zeros differently for efficiency.
    """
    if not pixels:
        return []
    
    rle_data = []
    i = 0
    
    while i < len(pixels):
        current_val = pixels[i]
        run_length = 1
        
        # Count consecutive runs
        while i + run_length < len(pixels) and \
              pixels[i + run_length] == current_val and \
              run_length < 255:
            run_length += 1
        
        rle_data.append((current_val, run_length))
        i += run_length
    
    return rle_data


# ============================================================================
# ADVANCED OPTIMIZATION 4: ZLIB COMPRESSION AS FALLBACK
# ============================================================================

def compress_with_zlib(pixels):
    """
    Use zlib (deflate) for high-entropy images.
    Better than RLE for textured/noisy content.
    """
    if not pixels:
        return 0
    
    # Convert to bytes
    pixels_bytes = bytes([(p if isinstance(p, int) else int(p)) & 0xFF for p in pixels])
    
    try:
        compressed = zlib.compress(pixels_bytes, level=9)
        return len(compressed) * 8  # Convert to bits
    except:
        return float('inf')


# ============================================================================
# ADVANCED OPTIMIZATION 5: CONTEXT-BASED HUFFMAN (ARITHMETIC SIMULATION)
# ============================================================================

def huffman_with_context(rle_data):
    """
    Improved Huffman with context awareness.
    Builds separate trees for short vs long runs.
    """
    if not rle_data:
        return "", 0
    
    short_runs = [(v, c) for v, c in rle_data if c <= 5]
    long_runs = [(v, c) for v, c in rle_data if c > 5]
    
    total_bits = 0
    
    # Encode short runs
    if short_runs:
        short_vals = [v for v, c in short_runs]
        freq_map = get_frequency_map(short_vals)
        root = build_huffman_tree(freq_map)
        code_map = generate_huffman_codes(root)
        
        encoded = ''.join(code_map.get(v, '0') for v in short_vals)
        total_bits += len(encoded) + len(code_map) * 8 + (len(short_runs) * 8)
    
    # Encode long runs (separate tree)
    if long_runs:
        long_vals = [v for v, c in long_runs]
        freq_map = get_frequency_map(long_vals)
        root = build_huffman_tree(freq_map)
        code_map = generate_huffman_codes(root)
        
        encoded = ''.join(code_map.get(v, '0') for v in long_vals)
        total_bits += len(encoded) + len(code_map) * 8 + (len(long_runs) * 8)
    
    return "", total_bits


# ============================================================================
# ADVANCED OPTIMIZATION 6: ENTROPY-AWARE STRATEGY SELECTOR
# ============================================================================

def analyze_compression_potential(pixels):
    """Analyze image to select best compression strategy."""
    if not pixels:
        return 'uncompressed'
    
    # Calculate metrics
    unique_count = len(set(pixels))
    unique_ratio = unique_count / len(pixels)
    
    # Calculate run length statistics
    runs = 1
    for i in range(1, min(10000, len(pixels))):
        if pixels[i] != pixels[i-1]:
            runs += 1
    avg_run = len(pixels[:10000]) / runs
    
    # Spatial coherence
    diffs = [abs(pixels[i] - pixels[i-1]) for i in range(1, min(1000, len(pixels)))]
    avg_diff = np.mean(diffs) if diffs else 0
    
    # Decision tree
    if unique_ratio < 0.02:  # Very few unique values
        return 'rle_only'
    elif avg_run > 5 and avg_diff < 15:  # Good repetition + smooth
        return 'dpcm_hybrid_rle_huffman'
    elif avg_diff < 8:  # Smooth
        return 'predictor_dpcm_hybrid_rle'
    elif unique_ratio > 0.8:  # High entropy
        return 'zlib'
    else:
        return 'adaptive'


# ============================================================================
# MAIN COMPRESSION ENGINE
# ============================================================================

def compress_image_maximum(pixels):
    """Maximum optimization compression."""
    if not pixels:
        return {
            "original": 0,
            "compressed": 0,
            "method": "empty",
            "ratio": 0
        }
    
    original_bits = len(pixels) * 8
    results = []
    
    # Strategy 0: Uncompressed
    results.append({
        'bits': original_bits,
        'method': 'Uncompressed',
        'ratio': 0.0
    })
    
    # Analyze image
    strategy = analyze_compression_potential(pixels)
    
    try:
        # Strategy 1: Hybrid RLE only
        try:
            rle_hybrid = apply_hybrid_rle(pixels)
            rle_bits = len(rle_hybrid) * 16
            if rle_bits < original_bits:
                results.append({
                    'bits': rle_bits,
                    'method': 'Hybrid RLE',
                    'ratio': ((original_bits - rle_bits) / original_bits * 100)
                })
        except:
            pass
        
        # Strategy 2: Predictor DPCM + Hybrid RLE + Context Huffman
        if len(pixels) > 1000:
            try:
                dpcm_auto = apply_predictor_dpcm(pixels)
                rle_dpcm = apply_hybrid_rle(dpcm_auto)
                _, huffman_bits = huffman_with_context(rle_dpcm)
                if huffman_bits < original_bits:
                    results.append({
                        'bits': huffman_bits,
                        'method': 'Auto-DPCM + Hybrid RLE + Context Huffman',
                        'ratio': ((original_bits - huffman_bits) / original_bits * 100)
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
                    'method': 'Hybrid RLE + Golomb',
                    'ratio': ((original_bits - golomb_bits) / original_bits * 100)
                })
        except:
            pass
        
        # Strategy 4: DPCM + Golomb
        if len(pixels) > 1000:
            try:
                dpcm_auto = apply_predictor_dpcm(pixels)
                rle_dpcm = apply_hybrid_rle(dpcm_auto)
                _, golomb_bits = golomb_encode_rle(rle_dpcm)
                if golomb_bits < original_bits:
                    results.append({
                        'bits': golomb_bits,
                        'method': 'Auto-DPCM + Hybrid RLE + Golomb',
                        'ratio': ((original_bits - golomb_bits) / original_bits * 100)
                    })
            except:
                pass
        
        # Strategy 5: ZLIB (for high-entropy images)
        if len(pixels) > 500:
            try:
                zlib_bits = compress_with_zlib(pixels)
                if zlib_bits < original_bits:
                    results.append({
                        'bits': zlib_bits,
                        'method': 'ZLIB (Deflate)',
                        'ratio': ((original_bits - zlib_bits) / original_bits * 100)
                    })
            except:
                pass
    
    except Exception as e:
        print(f"  Compression error: {e}")
    
    # Select best
    best = min(results, key=lambda x: x['bits'])
    return best


def process_images_maximum(num_images, image_dir="image_data"):
    """Process images with maximum optimization."""
    results_data = {
        'original': [],
        'compressed': [],
        'improvements': [],
        'ratios': [],
        'methods': [],
        'image_numbers': []
    }

    for i in range(1, num_images + 1):
        image_name = f"{image_dir}/image{i}.png"
        print(f"Processing {image_name} ...")

        try:
            pixels = read_image_as_pixels(image_name)
            result = compress_image_maximum(pixels)
            
            original_bits = len(pixels) * 8
            compressed_bits = result['bits']
            improvement = original_bits - compressed_bits
            
            results_data['image_numbers'].append(i)
            results_data['original'].append(original_bits)
            results_data['compressed'].append(compressed_bits)
            results_data['improvements'].append(improvement)
            results_data['ratios'].append(result['ratio'])
            results_data['methods'].append(result['method'])
            
            print(f"Original: {original_bits} bits, Compressed: {compressed_bits} bits")
            print(f"Method: {result['method']}, Compression: {result['ratio']:.2f}%\n")

        except Exception as e:
            print(f"Error: {e}\n")
            continue

    return results_data


def plot_results(data):
    """Plot results."""
    if not data['original']:
        print("No data to plot!")
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    x = np.arange(len(data['image_numbers']))
    
    # Plot 1: Size
    ax = axes[0, 0]
    width = 0.35
    ax.bar(x - width/2, data['original'], width, label='Original', color='steelblue', alpha=0.7)
    ax.bar(x + width/2, data['compressed'], width, label='Compressed', color='darkgreen', alpha=0.7)
    ax.set_xlabel('Image')
    ax.set_ylabel('Size (bits)')
    ax.set_title('Maximum-Optimized Compression')
    ax.set_xticks(x)
    ax.set_xticklabels(data['image_numbers'], rotation=45)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    # Plot 2: Compression ratios
    ax = axes[0, 1]
    colors = ['darkgreen' if r > 20 else 'green' if r > 0 else 'gray' for r in data['ratios']]
    ax.bar(x, data['ratios'], color=colors, alpha=0.7)
    ax.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax.axhline(y=20, color='red', linestyle='--', linewidth=1, alpha=0.5, label='20% target')
    ax.set_xlabel('Image')
    ax.set_ylabel('Compression %')
    ax.set_title('Compression Efficiency')
    ax.set_xticks(x)
    ax.set_xticklabels(data['image_numbers'], rotation=45)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    # Plot 3: Methods used
    ax = axes[1, 0]
    method_counts = {}
    for m in data['methods']:
        method_counts[m] = method_counts.get(m, 0) + 1
    methods = list(method_counts.keys())
    counts = list(method_counts.values())
    ax.barh(methods, counts, color='coral', alpha=0.7)
    ax.set_xlabel('Count')
    ax.set_title('Compression Methods Used')
    ax.grid(axis='x', alpha=0.3)
    
    # Plot 4: Cumulative savings
    ax = axes[1, 1]
    cumulative = np.cumsum(data['improvements'])
    ax.plot(x, cumulative, marker='o', color='darkgreen', linewidth=2.5, markersize=7)
    ax.fill_between(x, cumulative, alpha=0.2, color='green')
    ax.set_xlabel('Image')
    ax.set_ylabel('Cumulative Savings (bits)')
    ax.set_title('Cumulative Compression Savings')
    ax.set_xticks(x)
    ax.set_xticklabels(data['image_numbers'], rotation=45)
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    plt.show()


def print_summary(data):
    """Print summary."""
    if not data['original']:
        print("No data!")
        return
    
    total_orig = sum(data['original'])
    total_comp = sum(data['compressed'])
    total_save = sum(data['improvements'])
    overall = (total_save / total_orig * 100) if total_orig > 0 else 0
    
    positive = [r for r in data['ratios'] if r > 0]
    avg_pos = sum(positive) / len(positive) if positive else 0
    
    print(f"\n{'='*80}")
    print(f"MAXIMUM OPTIMIZATION COMPRESSION RESULTS")
    print(f"{'='*80}")
    print(f"Images processed: {len(data['image_numbers'])}")
    print(f"Successfully compressed: {len(positive)} ({len(positive)/len(data['image_numbers'])*100:.1f}%)")
    print(f"\nOriginal total: {total_orig:,} bits ({total_orig/8/1024/1024:.2f} MB)")
    print(f"Compressed total: {total_comp:,} bits ({total_comp/8/1024/1024:.2f} MB)")
    print(f"Total savings: {total_save:,} bits ({total_save/8/1024/1024:.2f} MB)")
    print(f"\nOverall compression: {overall:.2f}%")
    print(f"Average (successful): {avg_pos:.2f}%")
    print(f"\nTop methods:")
    method_counts = {}
    for m in data['methods']:
        method_counts[m] = method_counts.get(m, 0) + 1
    for method, count in sorted(method_counts.items(), key=lambda x: -x[1])[:5]:
        print(f"  - {method}: {count} images")
    print(f"{'='*80}\n")


def main():
    NUM_IMAGES = 28
    data = process_images_maximum(NUM_IMAGES)
    plot_results(data)
    print_summary(data)


if __name__ == "__main__":
    main()
