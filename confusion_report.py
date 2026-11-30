"""
Which topics the model mixes up, so the training examples can be fixed.

Uses the same cross-validation as evaluate_assistant.py (three folds,
five different splits). Every question the model answered directly with
the wrong topic is collected. Questions are grouped by the pair of topics
that were mixed up, most frequent first.

Run:  python confusion_report.py
Writes confusion_report.csv (every wrong answer, with how many of the five
splits got it wrong). Nothing is changed in the training data.

How to use the list:
- A pair with many mix-ups needs examples that show the difference
  (for example "sino ang nag-open ng record" is about who can see records,
  "paano mag-register ng pasyente" is about adding a patient).
- Read the question first: sometimes the label is the mistake, not the model.
- Write test questions for the pair before adding training examples.
"""

import csv
from collections import Counter, defaultdict
from pathlib import Path

from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold

from chatbot_engine import THRESHOLD, smalltalk_response
from train import build_model, load_dataset

BASE = Path(__file__).resolve().parent
SEEDS = range(5)
TOP_PAIRS = 15
EXAMPLES_PER_PAIR = 4


def wrong_answers():
    frame, _ = load_dataset()
    texts = frame["text"].to_numpy()
    targets = frame["label"].to_numpy()

    # (question, expected, predicted) -> confidences over the splits
    found = defaultdict(list)
    for seed in SEEDS:
        folds = StratifiedKFold(n_splits=3, shuffle=True, random_state=seed)
        for train_ids, test_ids in folds.split(texts, targets):
            fitted = clone(build_model()).fit(texts[train_ids], targets[train_ids])
            probabilities = fitted.predict_proba(texts[test_ids])
            labels = fitted.classes_
            for row, index in enumerate(test_ids):
                if smalltalk_response(texts[index]) is not None:
                    continue
                p = probabilities[row]
                best = int(p.argmax())
                predicted = labels[best]
                # Same as evaluate_assistant.py: below the threshold or
                # "out of scope" is not a direct answer.
                answered = p[best] >= THRESHOLD and predicted != "out_of_scope"
                if answered and predicted != targets[index]:
                    found[(texts[index], targets[index], predicted)].append(float(p[best]))
    return found


def main():
    found = wrong_answers()
    pairs = Counter()
    examples = defaultdict(list)
    for (question, expected, predicted), confidences in found.items():
        pair = tuple(sorted((expected, predicted)))
        pairs[pair] += len(confidences)
        examples[pair].append((len(confidences), max(confidences), question, expected, predicted))

    total = sum(pairs.values())
    print(f"Wrong direct answers: {total / len(SEEDS):.0f} per split on average\n")
    print(f"Topics mixed up most often (count over {len(SEEDS)} splits):\n")
    for pair, count in pairs.most_common(TOP_PAIRS):
        print(f"{count:4}  {pair[0]}  <->  {pair[1]}")
        for times, confidence, question, expected, predicted in sorted(examples[pair], reverse=True)[:EXAMPLES_PER_PAIR]:
            print(f"        {times}/{len(SEEDS)}  {confidence:.2f}  \"{question}\"  ({expected} -> {predicted})")
        print()

    target = BASE / "confusion_report.csv"
    with target.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["question", "expected", "predicted", "wrong_in_splits", "highest_confidence"])
        for (question, expected, predicted), confidences in sorted(found.items(), key=lambda item: -len(item[1])):
            writer.writerow([question, expected, predicted, len(confidences), f"{max(confidences):.2f}"])
    print(f"Saved: {target.name}")


if __name__ == "__main__":
    main()
