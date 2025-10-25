# main.py
import matplotlib.pyplot as plt
from read_image import read_image
from rle import rle
from huffman import get_frequency_map, build_huffman_tree, generate_huffman_codes

class Node:
    def __init__(self, freq, char=None):
        self.freq = freq
        self.char = char
        self.left = None
        self.right = None
    
    def __lt__(self, other):
        return self.freq < other.freq


def huffman_encode(data):
    freq_map = get_frequency_map(data)
    root = build_huffman_tree(freq_map)
    code_map = generate_huffman_codes(root)
    if len(code_map) == 1:
        # edge case for single unique char
        single_char = next(iter(code_map))
        code_map[single_char] = '0'
    encoded_data = ''.join(code_map[ch] for ch in data)
    return encoded_data, code_map


def process_images(num_images, image_dir="image_data"):
    original_sizes = []
    compressed_sizes = []
    huffman_sizes = []
    improvements = []
    image_numbers = []

    for i in range(1, num_images + 1):
        image_name = f"{image_dir}/image{i}.png"
        image_numbers.append(i)
        print(f"Processing {image_name} ...")

        try:
            binary_st = read_image(image_name)
            rle_binary_st = rle(binary_st)

            original_len = len(binary_st)
            rle_len = len(rle_binary_st)
            encoded_str, _ = huffman_encode(rle_binary_st)
            huff_len = len(encoded_str)

            original_sizes.append(original_len)
            compressed_sizes.append(rle_len)
            huffman_sizes.append(huff_len)
            improvements.append(original_len - rle_len)

            print(f"Original: {original_len}, RLE: {rle_len}, Huffman: {huff_len}, Saved after RLE: {original_len - rle_len}\n")

        except FileNotFoundError:
            print(f"⚠️ {image_name} not found. Skipping...\n")

    return image_numbers, original_sizes, compressed_sizes, huffman_sizes, improvements


def plot_compression_results(image_numbers, original_sizes, compressed_sizes, huffman_sizes, improvements):
    plt.figure(figsize=(14, 6))
    bar_width = 0.25
    x = range(len(image_numbers))

    original_pos = [i - bar_width for i in x]
    compressed_pos = x
    huffman_pos = [i + bar_width for i in x]

    plt.bar(original_pos, original_sizes, width=bar_width, label="Original Size")
    plt.bar(compressed_pos, compressed_sizes, width=bar_width, label="RLE Compressed Size")
    plt.bar(huffman_pos, huffman_sizes, width=bar_width, label="RLE + Huffman Encoded Size")

    improvement_percent = [(imp / orig) * 100 if orig > 0 else 0 for imp, orig in zip(improvements, original_sizes)]

    for pos, percent in zip(huffman_pos, improvement_percent):
        plt.text(pos, huffman_sizes[int(pos + bar_width // 2)], f'{percent:.1f}%', ha='center', va='bottom', fontsize=10, color='black')

    plt.xticks(ticks=x, labels=image_numbers)
    plt.title("Compression Comparison: Original vs RLE vs RLE + Huffman")
    plt.xlabel("Image Number")
    plt.ylabel("Size (bits)")
    plt.legend()
    plt.grid(axis='y')
    plt.tight_layout()
    plt.show()


def print_summary(improvements):
    if improvements:
        avg_improvement = sum(improvements) / len(improvements)
    else:
        avg_improvement = 0
    print(f"\nAverage improvement after RLE: {avg_improvement:.0f} bits per image")


def main():
    NUM_IMAGES = 28
    image_numbers, original_sizes, compressed_sizes, huffman_sizes, improvements = process_images(NUM_IMAGES)
    plot_compression_results(image_numbers, original_sizes, compressed_sizes, huffman_sizes, improvements)
    print_summary(improvements)


if __name__ == "__main__":
    main()
