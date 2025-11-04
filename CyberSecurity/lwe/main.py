# main_optimized_fixed.py
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from huffman import get_frequency_map, build_huffman_tree, generate_huffman_codes


def read_image_as_pixels(image_path):
    """Read image and return pixel values."""
    img = Image.open(image_path).convert('L')
    pixels = np.array(img).flatten()
    return pixels.tolist()


def estimate_entropy(pixels):
    """Estimate entropy (0=uniform, 1=max variation)."""
    unique_ratio = len(set(pixels)) / len(pixels) if pixels else 0
    return unique_ratio


# ============================================================================
# OPTIMIZATION 1: FIXED DPCM WITH PROPER CLIPPING
# ============================================================================

def apply_advanced_dpcm(pixels, predictor='delta'):
    """
    Fixed DPCM with proper clipping to avoid int8 overflow.
    """
    if not pixels or len(pixels) < 2:
        return pixels
    
    if predictor == 'delta':
        # Simple delta with proper clipping
        dpcm = [pixels[0]]
        for i in range(1, len(pixels)):
            diff = pixels[i] - pixels[i-1]
            # Clip to int8 range: -128 to 127
            diff = max(-128, min(127, diff))
            dpcm.append(diff)
        return dpcm
    
    elif predictor == 'linear':
        # Linear prediction with clipping
        if len(pixels) < 2:
            return pixels
        dpcm = [pixels[0], pixels[1]]
        for i in range(2, len(pixels)):
            predicted = int(2 * pixels[i-1] - pixels[i-2])
            predicted = np.clip(predicted, 0, 255)
            diff = pixels[i] - predicted
            diff = max(-128, min(127, diff))  # FIX: Proper clipping
            dpcm.append(diff)
        return dpcm
    
    else:  # median
        if len(pixels) < 2:
            return pixels
        dpcm = [pixels[0], pixels[1]]
        for i in range(2, len(pixels)):
            predicted = int(np.median([pixels[i-1], pixels[i-2]]))
            diff = pixels[i] - predicted
            diff = max(-128, min(127, diff))  # FIX: Proper clipping
            dpcm.append(diff)
        return dpcm


# ============================================================================
# OPTIMIZATION 2: ENHANCED RLE WITH PROPER ENCODING
# ============================================================================

def apply_enhanced_rle(pixels, max_run=255):
    """Enhanced RLE with proper encoding."""
    if not pixels:
        return []
    
    rle_data = []
    i = 0
    
    while i < len(pixels):
        current_val = pixels[i]
        run_length = 1
        
        while i + run_length < len(pixels) and \
              pixels[i + run_length] == current_val and \
              run_length < max_run:
            run_length += 1
        
        # Store (value, count) as tuple
        rle_data.append((current_val, run_length))
        i += run_length
    
    return rle_data


# ============================================================================
# OPTIMIZATION 3: CANONICAL HUFFMAN WITH COMPACT ENCODING
# ============================================================================

def huffman_encode_canonical(rle_data):
    """Canonical Huffman encoding."""
    if not rle_data:
        return "", {}, 0
    
    values = [val for val, count in rle_data]
    freq_map = get_frequency_map(values)
    root = build_huffman_tree(freq_map)
    code_map = generate_huffman_codes(root)
    
    if len(code_map) == 1:
        single_val = next(iter(code_map))
        code_map[single_val] = '0'
    
    # Canonical overhead
    canonical_overhead = len(code_map) * 8
    
    encoded_values = ''.join(code_map[val] for val in values)
    total_bits = len(encoded_values) + (len(rle_data) * 8) + canonical_overhead
    
    return encoded_values, code_map, total_bits


# ============================================================================
# OPTIMIZATION 4: CONTEXT-ADAPTIVE COMPRESSION
# ============================================================================

def analyze_image_characteristics(pixels):
    """Analyze image to determine best compression strategy."""
    if not pixels:
        return {}
    
    entropy = estimate_entropy(pixels)
    
    # Calculate spatial correlation
    diffs = [abs(pixels[i] - pixels[i-1]) for i in range(1, min(1000, len(pixels)))]
    avg_diff = np.mean(diffs) if diffs else 0
    
    profile = {
        'entropy': entropy,
        'avg_pixel_diff': avg_diff,
        'is_smooth': avg_diff < 10,
        'is_repetitive': entropy < 0.15,
        'size_small': len(pixels) < 1000,
    }
    
    return profile


# ============================================================================
# MAIN COMPRESSION FUNCTION
# ============================================================================

def compress_image_ultra_optimized(pixels):
    """Ultra-optimized compression with all strategies."""
    if not pixels:
        return {
            "original": 0,
            "compressed": 0,
            "method": "empty",
            "ratio": 0
        }
    
    original_bits = len(pixels) * 8
    results = []
    
    # Strategy 0: No compression
    results.append({
        'bits': original_bits,
        'method': 'Uncompressed',
        'ratio': 0.0
    })
    
    try:
        # Analyze image
        profile = analyze_image_characteristics(pixels)
        
        # Strategy 1: Enhanced RLE only
        try:
            rle_enhanced = apply_enhanced_rle(pixels)
            rle_bits = len(rle_enhanced) * 16
            if rle_bits < original_bits:
                results.append({
                    'bits': rle_bits,
                    'method': 'Enhanced RLE',
                    'ratio': ((original_bits - rle_bits) / original_bits * 100)
                })
        except Exception as e:
            pass  # Skip if fails
        
        # Strategy 2: Delta DPCM + Enhanced RLE + Canonical Huffman
        if not profile['size_small']:
            try:
                dpcm_delta = apply_advanced_dpcm(pixels, 'delta')
                rle_delta = apply_enhanced_rle(dpcm_delta)
                _, _, huffman_delta_bits = huffman_encode_canonical(rle_delta)
                if huffman_delta_bits < original_bits:
                    results.append({
                        'bits': huffman_delta_bits,
                        'method': 'Delta DPCM + RLE + Huffman',
                        'ratio': ((original_bits - huffman_delta_bits) / original_bits * 100)
                    })
            except Exception as e:
                pass  # Skip if fails
        
        # Strategy 3: Linear DPCM for smooth images
        if profile['is_smooth'] and not profile['size_small']:
            try:
                dpcm_linear = apply_advanced_dpcm(pixels, 'linear')
                rle_linear = apply_enhanced_rle(dpcm_linear)
                _, _, huffman_linear_bits = huffman_encode_canonical(rle_linear)
                if huffman_linear_bits < original_bits:
                    results.append({
                        'bits': huffman_linear_bits,
                        'method': 'Linear DPCM + RLE + Huffman',
                        'ratio': ((original_bits - huffman_linear_bits) / original_bits * 100)
                    })
            except Exception as e:
                pass  # Skip if fails
        
    except Exception as e:
        print(f"  Compression error: {e}")
    
    # Select best result
    best = min(results, key=lambda x: x['bits'])
    return best


def process_images_ultra_optimized(num_images, image_dir="image_data"):
    """Process all images with ultra-optimized compression."""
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
            result = compress_image_ultra_optimized(pixels)
            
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
            print(f"Image processing error: {e}\n")
            # Skip this image in visualization
            continue

    return results_data


def plot_ultra_optimized(data):
    """Plot ultra-optimized results."""
    # Ensure data is not empty
    if not data['original']:
        print("No valid data to plot!")
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    x = np.arange(len(data['image_numbers']))
    
    # Plot 1: Size comparison
    ax = axes[0, 0]
    width = 0.35
    ax.bar(x - width/2, data['original'], width, label='Original', color='steelblue', alpha=0.7)
    ax.bar(x + width/2, data['compressed'], width, label='Compressed', color='green', alpha=0.7)
    ax.set_xlabel('Image Number')
    ax.set_ylabel('Size (bits)')
    ax.set_title('Original vs Ultra-Optimized Compressed Size')
    ax.set_xticks(x)
    ax.set_xticklabels(data['image_numbers'])
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    # Plot 2: Compression ratios
    ax = axes[0, 1]
    colors = ['green' if r > 0 else 'gray' for r in data['ratios']]
    ax.bar(x, data['ratios'], color=colors, alpha=0.7)
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    ax.set_xlabel('Image Number')
    ax.set_ylabel('Compression Ratio (%)')
    ax.set_title('Compression Efficiency per Image')
    ax.set_xticks(x)
    ax.set_xticklabels(data['image_numbers'])
    ax.grid(axis='y', alpha=0.3)
    
    # Plot 3: Method distribution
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
    cumulative_savings = np.cumsum(data['improvements'])
    ax.plot(x, cumulative_savings, marker='o', color='darkgreen', linewidth=2, markersize=6)
    ax.fill_between(x, cumulative_savings, alpha=0.3, color='green')
    ax.set_xlabel('Image Number')
    ax.set_ylabel('Cumulative Savings (bits)')
    ax.set_title('Cumulative Compression Savings')
    ax.set_xticks(x)
    ax.set_xticklabels(data['image_numbers'])
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    plt.show()


def print_ultra_summary(data):
    """Print ultra-optimized summary."""
    if not data['original']:
        print("No data to summarize!")
        return
    
    total_original = sum(data['original'])
    total_compressed = sum(data['compressed'])
    total_savings = sum(data['improvements'])
    overall_ratio = (total_savings / total_original * 100) if total_original > 0 else 0
    
    positive = [r for r in data['ratios'] if r > 0]
    avg_positive = sum(positive) / len(positive) if positive else 0
    
    print(f"\n{'='*80}")
    print(f"ULTRA-OPTIMIZED COMPRESSION SUMMARY")
    print(f"{'='*80}")
    print(f"Total images processed: {len(data['image_numbers'])}")
    print(f"Successfully compressed: {len(positive)} ({len(positive)/len(data['image_numbers'])*100:.1f}%)")
    print(f"\nTotal original: {total_original:,} bits ({total_original/8/1024/1024:.2f} MB)")
    print(f"Total compressed: {total_compressed:,} bits ({total_compressed/8/1024/1024:.2f} MB)")
    print(f"Total savings: {total_savings:,} bits ({total_savings/8/1024/1024:.2f} MB)")
    print(f"\nOverall compression ratio: {overall_ratio:.2f}%")
    print(f"Average compression (successful): {avg_positive:.2f}%")
    print(f"\nMethods used:")
    method_counts = {}
    for m in data['methods']:
        method_counts[m] = method_counts.get(m, 0) + 1
    for method, count in sorted(method_counts.items(), key=lambda x: -x[1]):
        print(f"  - {method}: {count} images")
    print(f"{'='*80}\n")


def main():
    NUM_IMAGES = 28
    data = process_images_ultra_optimized(NUM_IMAGES)
    plot_ultra_optimized(data)
    print_ultra_summary(data)


if __name__ == "__main__":
    main()
