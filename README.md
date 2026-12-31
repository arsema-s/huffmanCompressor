# Huffman File Compressor

A lossless file compressor and decompressor written in Python, using Huffman coding. It works on the raw bytes of a file, so it accepts any file type. Only the standard library is needed (Python 3.6 or later).

## Usage

```bash
python huff.py compress   input.txt  output.huf
python huff.py decompress output.huf restored.txt
```

On an error, such as a missing or damaged file, the program prints a message and exits with a non-zero code.

## How it works

1. Count how often each byte appears.
2. Put one leaf node per byte into a min-heap.
3. Repeatedly remove the two smallest nodes and merge them, until one tree remains.
4. Read the codes from the tree: left is `0`, right is `1`. Frequent bytes get codes that are no longer than those of rare bytes.
5. Replace each byte with its code and pack the bits into bytes, padding the last one with zeros.

The decompressor reads the frequency table, rebuilds the same tree and follows it bit by bit.

**Tie-breaking:** when frequencies are equal, leaves are ordered by byte value and come before merged nodes. Merged nodes are ordered by when they were created.

## File format

| Part | Content |
|---|---|
| Signature | `HUF1` and a newline |
| Count | Number of distinct bytes, on its own line |
| Table | One `byte frequency` line per distinct byte, in byte order |
| Payload | The packed bits |

An empty file, or a file with only one distinct byte, has no payload.

A damaged archive is rejected if it has a wrong signature, an invalid table or a payload of the wrong length. There is no checksum, so some changes to the contents can go undetected.

## Testing

Put `huff.py` and the test script (here `test_huff.py`) in the same folder, then run:

```bash
python test_huff.py
```

## Results

| Input | Original (bytes) | Compressed (bytes) |
|---|---|---|
| Empty file | 0 | 7 |
| `A` × 1000 | 1000 | 15 |
| `BANANA` | 6 | 24 |
| `ABCD` | 4 | 28 |
| All 256 byte values | 256 | 1691 |
| `BANANA` × 1000 | 6000 | 1156 |

Repetitive data compresses well. Very small files, and files where all bytes are equally common, get bigger because the table adds overhead.

## Limitations

- The whole file is loaded into memory, so very large files are not practical.
- Already compressed files (such as ZIP or JPEG) usually do not get smaller.
