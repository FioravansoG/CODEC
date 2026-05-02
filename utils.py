import os
import struct
from arithmetic import arithmetic_encode, arithmetic_decode, build_model
from pgm import read_pgm, write_pgm

MAGIC = b"ARIT"

def _pack_bits(bitstream):
    bit_len = len(bitstream)
    padding = (-bit_len) % 8
    if padding:
        bitstream += "0" * padding
    data = bytearray()
    for i in range(0, len(bitstream), 8):
        data.append(int(bitstream[i:i + 8], 2))
    return bytes(data), bit_len

def _unpack_bits(data, bit_len):
    bits = []
    for b in data:
        bits.append(f"{b:08b}")
    return "".join(bits)[:bit_len]

def compute_residuals(pixels, maxval):
    mod = maxval + 1
    residuals = []
    prev = 0
    for p in pixels:
        residuals.append((p - prev) % mod)
        prev = p
    return residuals

def reconstruct_from_residuals(residuals, maxval):
    mod = maxval + 1
    pixels = []
    prev = 0
    for r in residuals:
        p = (r + prev) % mod
        pixels.append(p)
        prev = p
    return pixels

def save_codestream(filename, bitstream, freq):
    packed, bit_len = _pack_bits(bitstream)
    symbols = sorted(freq.keys())

    with open(filename, 'wb') as f:
        f.write(struct.pack(">4sIH", MAGIC, bit_len, len(symbols)))
        for s in symbols:
            f.write(struct.pack(">BI", s, freq[s]))
        f.write(packed)

def load_codestream(filename):
    with open(filename, 'rb') as f:
        magic, bit_len, symbol_count = struct.unpack(">4sIH", f.read(10))
        if magic != MAGIC:
            raise ValueError("Formato de codestream invalido")

        freq = {}
        for _ in range(symbol_count):
            s, count = struct.unpack(">BI", f.read(5))
            freq[s] = count

        packed = f.read()

    bitstream = _unpack_bits(packed, bit_len)
    symbols = sorted(freq.keys())
    cumulative = {}
    cum = 0

    for s in symbols:
        cumulative[s] = cum
        cum += freq[s]

    return bitstream, freq, cumulative, symbols, cum

def compress_image(input_file, output_code):
    w, h, maxval, pixels = read_pgm(input_file)

    residuals = compute_residuals(pixels, maxval)
    freq, cumulative, symbols, total = build_model(residuals)
    bitstream = arithmetic_encode(residuals, freq, cumulative, total)

    save_codestream(output_code, bitstream, freq)

    return len(pixels)

def decompress_image(code_file, output_pgm, width, height, maxval, length):
    bitstream, freq, cumulative, symbols, total = load_codestream(code_file)

    residuals = arithmetic_decode(bitstream, length, freq, cumulative, symbols, total)
    pixels = reconstruct_from_residuals(residuals, maxval)

    write_pgm(output_pgm, width, height, maxval, pixels)

def compression_ratio(original_file, compressed_file):
    original_size = os.path.getsize(original_file)
    compressed_size = os.path.getsize(compressed_file)

    return original_size / compressed_size