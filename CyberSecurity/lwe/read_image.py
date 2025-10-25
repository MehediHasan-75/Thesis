def read_image(image_path):
    """
    Reads an image file in binary mode and converts it into a binary string.
    Each byte of the image is represented as 8 bits (0s and 1s).

    Args:
        image_path (str): Path to the image file.

    Returns:
        str: Binary string representation of the image.
    """
    with open(image_path, "rb") as file:
        image_bytes = file.read()

    # Convert bytes to 8-bit binary string
    binary_data = ''.join(format(byte, '08b') for byte in image_bytes)

    return binary_data
