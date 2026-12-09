from adventofcode.shared import input_path


def main():
    with input_path().open() as f:
        lines = f.readlines()

    seed = lines[0].strip().split(": ")[1]
    pw_start = int(lines[1].strip().split(": ")[1])
    pw_len = int(lines[2].strip().split(": ")[1])

    curr = seed
    i = 1
    while len(curr) < pw_start + pw_len:
        curr += "".join(reversed(curr[i - 1 : 2 * i - 1]))
        i += 1
    print(curr[pw_start - 1: pw_start - 1 + pw_len])

    pw_start2 = pw_start + 100_000_000_000_000
    # Triangular number T_n = n*(n+1)/2
    


if __name__ == "__main__":
    main()
