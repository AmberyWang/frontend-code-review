"""Export blind prompts or score reviewed rule IDs. Does not call a model."""
import argparse
import json
from pathlib import Path
import re


def cases():
    text = (Path(__file__).resolve().parents[1] / "tests/cases.md").read_text(encoding="utf-8")
    rows = [line.strip("|").split("|") for line in text.splitlines() if line.startswith("| ")][2:]
    return {f"C{i:02}": (prompt.strip(), set(re.findall(r"FE-[A-Z0-9]+-\d{3}", expected)))
            for i, (prompt, expected) in enumerate(rows, 1)}


def score(predictions):
    truth = cases()
    if not isinstance(predictions, dict) or predictions.keys() != truth.keys():
        raise ValueError("Provide exactly one list for each case, including empty lists")
    tp = fp = fn = duplicates = clean = false_alarms = 0
    differences = {}
    for key, (_, want) in truth.items():
        ids = predictions[key]
        if not isinstance(ids, list) or not all(isinstance(i, str) and i.strip() for i in ids):
            raise ValueError(f"{key} must be a list of rule IDs")
        got = set(ids)
        tp += len(want & got)
        fp += len(got - want)
        fn += len(want - got)
        duplicates += len(ids) - len(got)
        if not want:
            clean += 1
            false_alarms += int(bool(got))
        if want != got or len(ids) != len(got):
            differences[key] = {"missing": sorted(want - got), "extra": sorted(got - want),
                                "duplicates": len(ids) - len(got)}
    return {"tp": tp, "fp": fp, "fn": fn, "duplicates": duplicates,
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None,
            "negative_case_fpr": false_alarms / clean if clean else None,
            "differences": differences}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path)
    args = parser.parse_args()
    if args.results:
        output = score(json.loads(args.results.read_text(encoding="utf-8")))
    else:
        output = {key: prompt for key, (prompt, _) in cases().items()}
    print(json.dumps(output, ensure_ascii=False, indent=2))
