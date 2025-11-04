import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from huffman import get_frequency_map, build_huffman_tree, generate_huffman_codes


def read_image_as_pixels(image_path):
    """Read image and return pixel values."""
    img = Image.open(image_path).convert('L')
    pixels = np.array(img).flatten()
    return pixels.tolist()


def calculate_entropy(pixels):
    """
    Calculate normalized entropy of pixel distribution.
    Returns value between 0 (uniform) and 1 (maximum entropy).
    """
    unique_ratio = len(set(pixels)) / len(pixels)
    return unique_ratio


def apply_dpcm(pixels):
    """Apply DPCM preprocessing."""
    if not pixels:
        return []
    dpcm_data = [pixels[0]]
    for i in range(1, len(pixels)):
        diff = pixels[i] - pixels[i-1]
        # Clip to valid range
        dpcm_data.append(max(-127, min(127, diff)))
    return dpcm_data


def apply_rle_on_pixels(pixels):
    """Apply RLE on pixel values."""
    if not pixels:
        return []
    
    rle_data = []
    current_val = pixels[0]
    count = 1
    
    for i in range(1, len(pixels)):
        if pixels[i] == current_val and count < 255:
            count += 1
        else:
            rle_data.append((current_val, count))
            current_val = pixels[i]
            count = 1
    
    rle_data.append((current_val, count))
    return rle_data


def calculate_rle_size_in_bits(rle_data):
    """Calculate bit size for RLE data (2 bytes per pair)."""
    return len(rle_data) * 16


def huffman_encode_rle_values(rle_data):
    """Encode RLE values using Huffman."""
    if not rle_data:
        return "", {}, 0
    
    values = [val for val, count in rle_data]
    freq_map = get_frequency_map(values)
    root = build_huffman_tree(freq_map)
    code_map = generate_huffman_codes(root)
    
    if len(code_map) == 1:
        single_val = next(iter(code_map))
        code_map[single_val] = '0'
    
    encoded_values = ''.join(code_map[val] for val in values)
    total_bits = len(encoded_values) + (len(rle_data) * 8)
    
    return encoded_values, code_map, total_bits


def compress_image_adaptive(pixels):
    """
    Adaptive compression: tries multiple strategies and picks the best.
    
    Returns:
        tuple: (compressed_bits, method_name, compression_ratio)
    """
    original_bits = len(pixels) * 8
    results = []
    
    # Strategy 1: No compression
    results.append({
        'bits': original_bits,
        'method': 'Uncompressed',
        'ratio': 0.0
    })
    
    # Strategy 2: RLE only (no DPCM)
    rle_data = apply_rle_on_pixels(pixels)
    rle_bits = calculate_rle_size_in_bits(rle_data)
    if rle_bits < original_bits:
        results.append({
            'bits': rle_bits,
            'method': 'RLE only',
            'ratio': ((original_bits - rle_bits) / original_bits * 100)
        })
    
    # Strategy 3: DPCM + RLE (for low-entropy images)
    entropy = calculate_entropy(pixels)
    if entropy < 0.5:  # Low entropy - try DPCM
        dpcm_pixels = apply_dpcm(pixels)
        dpcm_rle_data = apply_rle_on_pixels(dpcm_pixels)
        dpcm_rle_bits = calculate_rle_size_in_bits(dpcm_rle_data)
        if dpcm_rle_bits < original_bits:
            results.append({
                'bits': dpcm_rle_bits,
                'method': 'DPCM + RLE',
                'ratio': ((original_bits - dpcm_rle_bits) / original_bits * 100)
            })
        
        # Strategy 4: DPCM + RLE + Huffman
        _, code_map, huffman_bits = huffman_encode_rle_values(dpcm_rle_data)
        huffman_overhead = len(code_map) * 16
        huffman_total = huffman_bits + huffman_overhead
        if huffman_total < original_bits:
            results.append({
                'bits': huffman_total,
                'method': 'DPCM + RLE + Huffman',
                'ratio': ((original_bits - huffman_total) / original_bits * 100)
            })
    
    # Strategy 5: RLE + Huffman (no DPCM)
    _, code_map, huffman_bits = huffman_encode_rle_values(rle_data)
    huffman_overhead = len(code_map) * 16
    huffman_total = huffman_bits + huffman_overhead
    if huffman_total < original_bits:
        results.append({
            'bits': huffman_total,
            'method': 'RLE + Huffman',
            'ratio': ((original_bits - huffman_total) / original_bits * 100)
        })
    
    # Select best result
    best = min(results, key=lambda x: x['bits'])
    return best['bits'], best['method'], best['ratio']


def process_images_adaptive(num_images, image_dir="image_data"):
    """Process images with adaptive compression."""
    original_sizes = []
    compressed_sizes = []
    improvements = []
    compression_ratios = []
    methods = []
    image_numbers = []

    for i in range(1, num_images + 1):
        image_name = f"{image_dir}/image{i}.png"
        image_numbers.append(i)
        print(f"Processing {image_name} ...")

        try:
            pixels = read_image_as_pixels(image_name)
            original_bits = len(pixels) * 8
            
            compressed_bits, method, ratio = compress_image_adaptive(pixels)
            
            original_sizes.append(original_bits)
            compressed_sizes.append(compressed_bits)
            improvements.append(original_bits - compressed_bits)
            compression_ratios.append(ratio)
            methods.append(method)
            
            print(f"Original: {original_bits} bits, Compressed: {compressed_bits} bits")
            print(f"Method: {method}, Compression: {ratio:.2f}%\n")

        except Exception as e:
            print(f"Error: {e}\n")

    return image_numbers, original_sizes, compressed_sizes, improvements, compression_ratios, methods


def plot_adaptive_results(image_numbers, original_sizes, compressed_sizes, compression_ratios):
    """Plot adaptive compression results."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    # Plot 1: Size comparison
    bar_width = 0.35
    x = range(len(image_numbers))
    x1 = [i - bar_width/2 for i in x]
    x2 = [i + bar_width/2 for i in x]
    
    ax1.bar(x1, original_sizes, width=bar_width, label="Original Size", color='steelblue', alpha=0.8)
    ax1.bar(x2, compressed_sizes, width=bar_width, label="Compressed Size", color='green', alpha=0.8)
    
    ax1.set_xticks(x)
    ax1.set_xticklabels(image_numbers)
    ax1.set_xlabel("Image Number")
    ax1.set_ylabel("Size (bits)")
    ax1.set_title("Adaptive Compression: Original vs Compressed Size")
    ax1.legend()
    ax1.grid(axis='y', alpha=0.3)
    
    # Plot 2: Compression ratios
    colors = ['green' if r >= 0 else 'red' for r in compression_ratios]
    ax2.bar(x, compression_ratios, color=colors, alpha=0.7)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(image_numbers)
    ax2.set_xlabel("Image Number")
    ax2.set_ylabel("Compression Ratio (%)")
    ax2.set_title("Compression Efficiency per Image")
    ax2.grid(axis='y', alpha=0.3)
    
    # Add percentage labels
    for i, (ratio, y_pos) in enumerate(zip(compression_ratios, compression_ratios)):
        ax2.text(i, y_pos + 2 if y_pos >= 0 else y_pos - 2, 
                f'{ratio:.1f}%', ha='center', va='bottom' if y_pos >= 0 else 'top', 
                fontsize=8, color='black')
    
    plt.tight_layout()
    plt.show()


def print_detailed_summary(improvements, original_sizes, compression_ratios, methods):
    """Print comprehensive summary statistics."""
    total_original = sum(original_sizes)
    total_compressed = total_original - sum(improvements)
    overall_ratio = (sum(improvements) / total_original * 100) if total_original > 0 else 0
    
    positive_compressions = [r for r in compression_ratios if r > 0]
    avg_positive = sum(positive_compressions) / len(positive_compressions) if positive_compressions else 0
    
    print(f"\n{'='*70}")
    print(f"ADAPTIVE COMPRESSION SUMMARY")
    print(f"{'='*70}")
    print(f"Total images processed: {len(original_sizes)}")
    print(f"Images with compression: {len(positive_compressions)} ({len(positive_compressions)/len(original_sizes)*100:.1f}%)")
    print(f"Images uncompressed: {len(compression_ratios) - len(positive_compressions)}")
    print(f"\nTotal original size: {total_original:,} bits ({total_original/8/1024/1024:.2f} MB)")
    print(f"Total compressed size: {total_compressed:,} bits ({total_compressed/8/1024/1024:.2f} MB)")
    print(f"Total savings: {sum(improvements):,} bits ({sum(improvements)/8/1024/1024:.2f} MB)")
    print(f"\nOverall compression ratio: {overall_ratio:.2f}%")
    print(f"Average compression (successful): {avg_positive:.2f}%")
    print(f"\nMethods used:")
    method_counts = {}
    for m in methods:
        method_counts[m] = method_counts.get(m, 0) + 1
    for method, count in sorted(method_counts.items(), key=lambda x: -x[1]):
        print(f"  - {method}: {count} images")
    print(f"{'='*70}\n")


def main():
    NUM_IMAGES = 28
    results = process_images_adaptive(NUM_IMAGES)
    image_numbers, original_sizes, compressed_sizes, improvements, compression_ratios, methods = results
    plot_adaptive_results(image_numbers, original_sizes, compressed_sizes, compression_ratios)
    print_detailed_summary(improvements, original_sizes, compression_ratios, methods)


if __name__ == "__main__":
    main()
