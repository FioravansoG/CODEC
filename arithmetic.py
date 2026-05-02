from collections import Counter

DEFAULT_PRECISION = 32

def build_model(data):
    freq = Counter(data)
    symbols = sorted(freq.keys())

    cumulative = {}
    cum = 0
    for s in symbols:
        cumulative[s] = cum
        cum += freq[s]

    return freq, cumulative, symbols, cum

def arithmetic_encode(data, freq, cumulative, total, precision=DEFAULT_PRECISION):
    full = 1 << precision
    half = full >> 1
    q1 = half >> 1
    q3 = q1 * 3

    low = 0
    high = full - 1
    pending = 0
    bits = []

    for symbol in data:
        range_ = high - low + 1
        sym_low = cumulative[symbol]
        sym_high = sym_low + freq[symbol]

        high = low + (range_ * sym_high) // total - 1
        low = low + (range_ * sym_low) // total

        while True:
            if high < half:
                bits.append('0')
                if pending:
                    bits.extend('1' for _ in range(pending))
                    pending = 0
                low = low * 2
                high = high * 2 + 1
            elif low >= half:
                bits.append('1')
                if pending:
                    bits.extend('0' for _ in range(pending))
                    pending = 0
                low = (low - half) * 2
                high = (high - half) * 2 + 1
            elif low >= q1 and high < q3:
                pending += 1
                low = (low - q1) * 2
                high = (high - q1) * 2 + 1
            else:
                break

    pending += 1
    if low < q1:
        bits.append('0')
        bits.extend('1' for _ in range(pending))
    else:
        bits.append('1')
        bits.extend('0' for _ in range(pending))

    return ''.join(bits)

def arithmetic_decode(bitstream, length, freq, cumulative, symbols, total, precision=DEFAULT_PRECISION):
    full = 1 << precision
    half = full >> 1
    q1 = half >> 1
    q3 = q1 * 3

    low = 0
    high = full - 1
    value = 0

    it = iter(bitstream)
    for _ in range(precision):
        try:
            bit = next(it)
        except StopIteration:
            bit = '0'
        value = (value << 1) | (1 if bit == '1' else 0)

    data = []
    for _ in range(length):
        range_ = high - low + 1
        scaled = ((value - low + 1) * total - 1) // range_

        # Linear search is OK for <= 256 symbols.
        for s in symbols:
            sym_low = cumulative[s]
            sym_high = sym_low + freq[s]
            if sym_low <= scaled < sym_high:
                data.append(s)
                high = low + (range_ * sym_high) // total - 1
                low = low + (range_ * sym_low) // total
                break

        while True:
            if high < half:
                low = low * 2
                high = high * 2 + 1
                try:
                    bit = next(it)
                except StopIteration:
                    bit = '0'
                value = (value * 2) + (1 if bit == '1' else 0)
            elif low >= half:
                low = (low - half) * 2
                high = (high - half) * 2 + 1
                value = (value - half) * 2
                try:
                    bit = next(it)
                except StopIteration:
                    bit = '0'
                value += 1 if bit == '1' else 0
            elif low >= q1 and high < q3:
                low = (low - q1) * 2
                high = (high - q1) * 2 + 1
                value = (value - q1) * 2
                try:
                    bit = next(it)
                except StopIteration:
                    bit = '0'
                value += 1 if bit == '1' else 0
            else:
                break

    return data