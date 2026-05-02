def read_pgm(filename):
    with open(filename, 'r') as f:
        lines = f.readlines()

    lines = [line.strip() for line in lines if not line.startswith('#')]

    assert lines[0] == 'P2'

    dims = lines[1].split()
    width, height = int(dims[0]), int(dims[1])
    maxval = int(lines[2])

    pixels = []
    for line in lines[3:]:
        pixels.extend([int(x) for x in line.split()])

    return width, height, maxval, pixels


def write_pgm(filename, width, height, maxval, pixels):
    with open(filename, 'w') as f:
        f.write("P2\n")
        f.write(f"{width} {height}\n")
        f.write(f"{maxval}\n")

        for i, p in enumerate(pixels):
            f.write(f"{p} ")
            if (i + 1) % width == 0:
                f.write("\n")