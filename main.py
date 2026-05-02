from pgm import *
from arithmetic import *
from utils import *

def process_image(input_path, name):
    w, h, maxval, pixels = read_pgm(input_path)

    residuals = compute_residuals(pixels, maxval)
    freq, cumulative, symbols, total = build_model(residuals)
    bitstream = arithmetic_encode(residuals, freq, cumulative, total)

    code_path = f"codestreams/{name}.code"
    save_codestream(code_path, bitstream, freq)

    decoded_residuals = arithmetic_decode(bitstream, len(pixels), freq, cumulative, symbols, total)
    decoded_pixels = reconstruct_from_residuals(decoded_residuals, maxval)

    output_path = f"reconstruidas/{name}-rec.pgm"
    write_pgm(output_path, w, h, maxval, decoded_pixels)

    ratio = compression_ratio(input_path, code_path)

    print(f"{name} → taxa de compressão: {ratio:.2f}")


if __name__ == "__main__":
    process_image("imagens/quadrado_ascii.pgm", "quadrado_ascii")
    process_image("imagens/lena_ascii.pgm", "lena_ascii")
    process_image("imagens/baboon_ascii.pgm", "baboon_ascii")