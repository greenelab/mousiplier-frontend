"""Reproduce the archived LV41 example from the public, 196-variable model."""

import argparse
import csv
import hashlib
from itertools import combinations
from math import sqrt
from pathlib import Path

# The seven selected genes and 13 other nodes from Zhang et al. (2024), Fig. 4A.
SELECTED = "Gpr6 Gpr88 Pde10a Gng7 Ppp1r1b Pde1b Adora2a".split()
OTHERS = "Drd1 Rxrg Krt9 Scn4b Dgkb Chrm4 Mchr1 Rasd2 Ptpn5 Cpne5 Phactr1 Drd2 Penk".split()
CHECKSUMS = {
    "filtered_Z.tsv": "0208ce3480fc5e13dd8d1f478447ea8ed42f2b8194e6924dd451d0e59386d853",
    "filtered_U.tsv": "2aa089b1926524193c0a750c43e09eb6687ec7c8ab1d57501838003b13f14e3e",
}


def matrix(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != CHECKSUMS[path.name]:
        raise ValueError(f"Expected the published 196-variable matrix at {path}")
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t")
        # R used unlabelled row names, so the header is one cell shorter.
        header = next(reader)
        assert len(header) == 196 and header[40] in ("V41", "LV41")
        for row in reader:
            yield row[0], list(map(float, row[1:]))


def centered_unit_vector(row):
    mean = sum(row) / len(row)
    norm = sqrt(sum((value - mean) ** 2 for value in row))
    return [(value - mean) / norm for value in row]


def example(folder):
    genes = {name: row for name, row in matrix(folder / "filtered_Z.tsv")
             if name in SELECTED + OTHERS}
    print("gene\tLV41_weight")
    for name in SELECTED:
        print(f"{name}\t{genes[name][40]:.3f}")

    print("\ngene_set\tLV41_weight")
    sets = [(row[40], name) for name, row in matrix(folder / "filtered_U.tsv") if row[40] > 0]
    for weight, name in sorted(sets, reverse=True):
        print(f"{name}\t{weight:.4f}")

    # Illustrative edges reconstructed from the public model, independent of
    # the historical API. Each link touches at least one selected gene.
    vectors = {name: centered_unit_vector(row) for name, row in genes.items()}
    print("\ngene_a\tgene_b\tpearson_r")
    for a, b in combinations(SELECTED + OTHERS, 2):
        if a not in SELECTED:
            break
        r = sum(x * y for x, y in zip(vectors[a], vectors[b]))
        if r >= 0.87:
            print(f"{a}\t{b}\t{r:.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path, help="Path to mousiplier/output")
    example(parser.parse_args().output_directory)
