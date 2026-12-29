import os
import sys


class HuffmanNode:
    def __init__(self, freq, data, left=None, right=None):
        self.freq = freq
        self.data = data
        self.left = left
        self.right = right


def generate_tree(mapping):
    queue = [HuffmanNode(mapping[b], b) for b in mapping]

    while len(queue) > 1:
        queue.sort(key=lambda x: (x.freq, x.data))
        first = queue.pop(0)
        second = queue.pop(0)
        queue.append(HuffmanNode(first.freq + second.freq,
                                 min(first.data, second.data), first, second))

    return queue[0]


def set_binary(node, code, codes):
    if node.left is None:
        codes[node.data] = code
    else:
        set_binary(node.left, code + "0", codes)
        set_binary(node.right, code + "1", codes)


def encode(data):
    mapping = {}
    for b in data:
        mapping[b] = mapping.get(b, 0) + 1

    header = f"HUF1\n{len(mapping)}\n"
    for b in sorted(mapping):
        header += f"{b} {mapping[b]}\n"

    if len(mapping) < 2:
        return header.encode()

    codes = {}
    set_binary(generate_tree(mapping), "", codes)
    bits = "".join(codes[b] for b in data)
    packed = bytes(int(bits[i:i + 8].ljust(8, "0"), 2) for i in range(0, len(bits), 8))
    return header.encode() + packed


def read_header(archive):
    if not archive.startswith(b"HUF1\n"):
        raise ValueError("the signature is wrong, so it isn't a HUF1 file")

    try:
        count, rest = archive[5:].split(b"\n", 1)
        k = int(count)
        *lines, payload = rest.split(b"\n", k)
    except ValueError:
        raise ValueError("the header is incomplete")

    if len(lines) != k:
        raise ValueError("a line is missing from the frequency table")

    mapping = {}
    for line in lines:
        try:
            b, freq = map(int, line.split())
        except ValueError:
            raise ValueError("a frequency table entry is missing or garbled")
        if not 0 <= b <= 255 or freq < 1 or b in mapping:
            raise ValueError("a frequency table entry is invalid")
        mapping[b] = freq

    return mapping, payload


def decode(archive):
    mapping, payload = read_header(archive)

    if len(mapping) < 2:
        if payload:
            raise ValueError("there is extra data after the header")
        return b"".join(bytes([b]) * mapping[b] for b in mapping)

    root = generate_tree(mapping)
    node = root
    result = bytearray()
    used = 0

    for bit in "".join(f"{byte:08b}" for byte in payload):
        if len(result) == root.freq:
            break
        node = node.left if bit == "0" else node.right
        used += 1
        if node.left is None:
            result.append(node.data)
            node = root

    if len(result) != root.freq:
        raise ValueError("the compressed data ends too early")
    if len(payload) != (used + 7) // 8:
        raise ValueError("there is extra data at the end")

    return bytes(result)


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("compress", "decompress"):
        sys.exit("Try: python3 huff.py compress (or decompress) input output")

    command, source, target = sys.argv[1:]

    if os.path.abspath(source) == os.path.abspath(target):
        sys.exit("Pick a different output name so your file isn't overwritten.")

    try:
        with open(source, "rb") as f:
            data = f.read()

        result = encode(data) if command == "compress" else decode(data)

        with open(target, "wb") as f:
            f.write(result)
    except OSError as e:
        sys.exit(f"Couldn't open or save {e.filename}.")
    except ValueError as e:
        sys.exit(f"Couldn't restore this file: {e}.")

    if command == "compress":
        saved = f"{100 * (1 - len(result) / len(data)):.2f}%" if data else "N/A"
        print(f"Original: {len(data)} bytes")
        print(f"Compressed: {len(result)} bytes")
        print(f"Saved: {saved}")
    else:
        print("Your file has been restored.")


if __name__ == "__main__":
    main()