# from string_to_binary import string_to_binary
# from rle import rle
# with open("data.txt", "r", encoding="utf-8") as file:
#     st = file.read().strip()

# binary_st = string_to_binary(st)

# rle_binary_st = rle(binary_st)
# print(f"Size of binary string is {len(binary_st)}")
# print(f"Size of rle_binary string is {len(rle_binary_st)}")
# # print(rle_binary_st)

# from read_image import read_image
# from rle import rle

# # Read and convert image to binary string
# binary_st = read_image("image15.png")

# # Apply Run-Length Encoding
# rle_binary_st = rle(binary_st)

# # Compare sizes
# print(f"Size of binary string is {len(binary_st)} bits")
# print(f"Size of RLE binary string is {len(rle_binary_st)} bits")
# print(f"Improved {len(binary_st) - len(rle_binary_st)}")

import matplotlib.pyplot as plt
from read_image import read_image
from rle import rle

def process_images(num_images, image_dir="image_data"):
    """
    Processes images to get original sizes, compressed sizes, and improvements.
    
    Args:
        num_images (int): Number of images to process.
        image_dir (str): Directory path where images are stored.
        
    Returns:
        image_numbers (list): List of image indices.
        original_sizes (list): List of original image sizes in bits.
        compressed_sizes (list): List of RLE compressed sizes in bits.
        improvements (list): List of bit improvements (original - compressed).
    """
    original_sizes = []
    compressed_sizes = []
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
            compressed_len = len(rle_binary_st)
            improvement = original_len - compressed_len
            
            original_sizes.append(original_len)
            compressed_sizes.append(compressed_len)
            improvements.append(improvement)
            
            print(f"Original: {original_len}, RLE: {compressed_len}, Saved: {improvement}\n")
        except FileNotFoundError:
            print(f"⚠️ {image_name} not found. Skipping...\n")
            
    return image_numbers, original_sizes, compressed_sizes, improvements

def plot_compression_results(image_numbers, original_sizes, compressed_sizes, improvements):
    """
    Plots a grouped bar chart of original and compressed sizes,
    with improvement percentages labeled above compressed bars.
    """
    plt.figure(figsize=(12, 6))
    bar_width = 0.4
    x = range(len(image_numbers))
    
    original_pos = [i - bar_width / 2 for i in x]
    compressed_pos = [i + bar_width / 2 for i in x]
    
    bars_original = plt.bar(original_pos, original_sizes, width=bar_width, label="Original Size")
    bars_compressed = plt.bar(compressed_pos, compressed_sizes, width=bar_width, label="RLE Compressed Size")
    
    improvement_percent = [
        (imp / orig) * 100 if orig > 0 else 0
        for imp, orig in zip(improvements, original_sizes)
    ]
    
    for bar, percent in zip(bars_compressed, improvement_percent):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, height, f'{percent:.1f}%', 
                 ha='center', va='bottom', fontsize=10, color='black')
                 
    plt.xticks(ticks=x, labels=image_numbers)
    plt.title("RLE Compression Comparison")
    plt.xlabel("Image Number")
    plt.ylabel("Size (bits)")
    plt.legend()
    plt.grid(axis='y')
    plt.tight_layout()
    plt.show()

def print_summary(improvements):
    """
    Prints the average improvement in bits per image.
    """
    if improvements:
        avg_improvement = sum(improvements) / len(improvements)
    else:
        avg_improvement = 0
    print(f"\nAverage improvement: {avg_improvement:.0f} bits per image")

def main():
    NUM_IMAGES = 28
    image_numbers, original_sizes, compressed_sizes, improvements = process_images(NUM_IMAGES)
    plot_compression_results(image_numbers, original_sizes, compressed_sizes, improvements)
    print_summary(improvements)

if __name__ == "__main__":
    main()
