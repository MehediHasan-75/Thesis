# huffman.py (same as before, optimized for tokens)
import heapq

class Node:
    def __init__(self, freq, char=None):
        self.freq = freq
        self.char = char
        self.left = None
        self.right = None
    
    def __lt__(self, other):
        return self.freq < other.freq

def get_frequency_map(data):
    """Calculate frequency of each character/token."""
    freq_map = {}
    for ch in data:
        freq_map[ch] = freq_map.get(ch, 0) + 1
    return freq_map

def build_huffman_tree(freq_map):
    """Build Huffman tree from frequency map."""
    if not freq_map:
        return None
    
    pq = [Node(freq, char) for char, freq in freq_map.items()]
    heapq.heapify(pq)

    while len(pq) > 1:
        left = heapq.heappop(pq)
        right = heapq.heappop(pq)
        merged = Node(left.freq + right.freq)
        merged.left = left
        merged.right = right
        heapq.heappush(pq, merged)

    return pq[0] if pq else None

def generate_huffman_codes(node, curr_code="", code_map=None):
    """Generate Huffman codes from tree."""
    if code_map is None:
        code_map = {}
    
    if node is None:
        return code_map
    
    if node.char is not None:
        code_map[node.char] = curr_code if curr_code else "0"
    else:
        if node.left:
            generate_huffman_codes(node.left, curr_code + "0", code_map)
        if node.right:
            generate_huffman_codes(node.right, curr_code + "1", code_map)
    
    return code_map
