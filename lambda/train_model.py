"""Train the optional TF-IDF + logistic-regression layer.

Usage (Saturday, with a subset of your fraud dataset):
    pip install scikit-learn
    python3 train_model.py data.csv      # columns: text,label  (label: 1=fraud, 0=legit)

Writes model.pkl next to handler.py. The Lambda picks it up automatically.
Keep the CSV small (a few thousand rows) so the Lambda package stays light.
Do not commit your full private dataset to the public repo - ship only
model.pkl and this script, and describe the data in the README instead.
"""
import csv
import pickle
import sys

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


def main(path: str) -> None:
    texts, labels = [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            texts.append(row["text"])
            labels.append(int(row["label"]))
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    model.fit(texts, labels)
    with open("model.pkl", "wb") as fh:
        pickle.dump(model, fh)
    print(f"Trained on {len(texts)} rows -> model.pkl")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data.csv")
