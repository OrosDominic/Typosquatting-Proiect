
import csv
from pathlib import Path
from distance import KEYBOARD, CHIRILICE

TRAIN = ["magazin", "atelier", "galerie", "gradina", "cinema", "biblioteca"]
TEST = ["catalog", "laborator", "festival", "planetariu"]

# Inlocuire cu o tasta de langa ea, pe acelasi rand QWERTY.
NEIGHBORS = {}
for row in KEYBOARD:
    for pos, ch in enumerate(row):
        NEIGHBORS[ch] = row[pos + 1] if pos + 1 < len(row) else row[pos - 1]

LAT_TO_CYR = {latin: cyr for cyr, latin in CHIRILICE.items()}


def keyboard_double(base):
    text = list(base)
    for i in (0, 1):
        text[i] = NEIGHBORS[text[i]]
    return "".join(text)


def cyrillic_double(base):
    text = list(base)
    positions = [i for i, ch in enumerate(text) if ch in LAT_TO_CYR][:2]
    if len(positions) != 2:
        raise ValueError("Numele trebuie sa aiba doua litere convertibile: " + base)
    for i in positions:
        text[i] = LAT_TO_CYR[text[i]]
    return "".join(text)


def variants(base):
    return [
        (base[:2] + base[3:], 1, "stergere"),
        (base[:2] + "x" + base[2:], 1, "inserare"),
        (base[:2] + base[3] + base[2] + base[4:], 1, "inversare"),
        (keyboard_double(base), 1, "doua_taste_vecine"),
        (cyrillic_double(base), 1, "doua_litere_chirilice"),
        (base[1:] + "z", 1, "doua_modificari"),
        (base, 0, "control_identic"),
        ("pescuit", 0, "control_diferit"),
        (base + "s", 0, "control_apropiat_1"),
        (base + "zz", 0, "control_apropiat_2"),
    ]


def main():
    rows = []
    for split, bases in (("train", TRAIN), ("test", TEST)):
        for base in bases:
            for value, label, kind in variants(base):
                rows.append({
                    "split": split,
                    "reference": base + ".test",
                    "candidate": value + ".test",
                    "label": label,
                    "type": kind,
                })

    output = Path(__file__).resolve().parent / "data" / "demo_pairs.csv"
    output.parent.mkdir(exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["split", "reference", "candidate", "label", "type"])
        writer.writeheader()
        writer.writerows(rows)
    print("Creat:", output, "-", len(rows), "perechi artificiale")


if __name__ == "__main__":
    main()
