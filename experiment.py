
import csv
from pathlib import Path
from distance import damerau_levenshtein, keyboard_distance, homograph_distance

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "demo_pairs.csv"
OUTPUT = ROOT / "results"
METHODS = {
    "DL_OSA": damerau_levenshtein,
    "QWERTY": keyboard_distance,
    "QWERTY_CHIRILIC": homograph_distance,
}

THRESHOLDS = [1.0, 2.0]


def load_data():
    rows = []
    seen = set()
    with DATA.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            ref = row["reference"].strip().lower()
            cand = row["candidate"].strip().lower()
            split = row["split"].strip().lower()
            if not ref.endswith(".test") or not cand.endswith(".test"):
                raise ValueError("Se accepta numai domenii fictive .test")
            if ref.count(".") != 1 or cand.count(".") != 1 or not ref[:-5] or not cand[:-5]:
                raise ValueError("Format de domeniu neasteptat sau nume gol")
            if not row["type"].strip():
                raise ValueError("Tip de modificare lipsa")
            if split not in ("train", "test") or row["label"] not in ("0", "1"):
                raise ValueError("Split sau eticheta invalida")
            key = (split, ref, cand)
            if key in seen:
                raise ValueError("Pereche duplicata: " + str(key))
            seen.add(key)
            rows.append({"split": split, "base": ref[:-5], "candidate": cand[:-5],
                         "label": int(row["label"]), "type": row["type"]})
    if not rows:
        raise ValueError("Set gol")
    train_bases = {r["base"] for r in rows if r["split"] == "train"}
    test_bases = {r["base"] for r in rows if r["split"] == "test"}
    if train_bases & test_bases:
        raise ValueError("Aceeasi referinta in train si test")
    return rows


def predict(base, candidate, score, threshold):

    return int(candidate != base and score <= threshold)


def measures(records):
    tp = sum(r["label"] == 1 and r["prediction"] == 1 for r in records)
    fp = sum(r["label"] == 0 and r["prediction"] == 1 for r in records)
    fn = sum(r["label"] == 1 and r["prediction"] == 0 for r in records)
    tn = sum(r["label"] == 0 and r["prediction"] == 0 for r in records)
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
    fpr = fp / (fp + tn) if fp + tn else 0
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn, "precision": precision,
            "recall": recall, "f1": f1, "fpr": fpr}


def main():
    rows = load_data()
    OUTPUT.mkdir(exist_ok=True)
    print("Validare date: OK -", len(rows), "perechi, fara duplicate si fara suprapunere a referintelor")
    print("Train:", sum(r["split"] == "train" for r in rows),
          "| Test:", sum(r["split"] == "test" for r in rows))

    details = []
    metrics_rows = []
    for threshold in THRESHOLDS:
        for method, function in METHODS.items():
            predictions = []
            for row in rows:
                if row["split"] != "test":
                    continue
                score = function(row["base"], row["candidate"])
                prediction = predict(row["base"], row["candidate"], score, threshold)
                entry = {**row, "method": method, "threshold": threshold,
                         "score": score, "prediction": prediction}
                details.append(entry)
                predictions.append(entry)
            summary = measures(predictions)
            metrics_rows.append({"method": method, "threshold": threshold, **summary})

    print(f"{'Metoda':<19} {'Prag':>4} {'TP':>4} {'FP':>4} {'FN':>4} {'TN':>4} {'Prec.':>8} {'Recall':>8} {'FPR':>8}")
    print("-" * 77)
    for r in metrics_rows:
        print(f"{r['method']:<19} {r['threshold']:>4g} {r['TP']:>4} {r['FP']:>4} {r['FN']:>4} {r['TN']:>4} {r['precision']:>8.1%} {r['recall']:>8.1%} {r['fpr']:>8.1%}")

    with (OUTPUT / "metrics.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(metrics_rows[0].keys()))
        w.writeheader()
        w.writerows(metrics_rows)
    with (OUTPUT / "predictions.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(details[0].keys()))
        w.writeheader()
        w.writerows(details)

    print("\nSalvat: results/metrics.csv si results/predictions.csv")



if __name__ == "__main__":
    main()
