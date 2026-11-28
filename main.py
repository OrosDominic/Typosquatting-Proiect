
from distance import damerau_levenshtein, keyboard_distance, homograph_distance

# Exemple fictive
exemple = [
    ("magazin", "magazn"),
    ("magazin", "magazinn"),
    ("magazin", "magzain"),
    ("magazin", "magszin"),
    ("magazin", "mаgаzin"),
    ("magazin", "atelier")
]

print(f"{'Original':<15} {'Modificat':<15} {'DL (OSA)':<12} {'QWERTY':<10} {'CHIRILIC':<10}")
print("-" * 65)

for original, modificat in exemple:
    dl = damerau_levenshtein(original, modificat)
    qwerty = keyboard_distance(original, modificat)
    chirilic = homograph_distance(original, modificat)

    print(f"{original:<15} {modificat:<15} {dl:<12g} {qwerty:<10g} {chirilic:<10g}")
