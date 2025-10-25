def string_to_binary(text):
    result = ''
    for ch in text:
        result += format(ord(ch), '08b')
    return result
