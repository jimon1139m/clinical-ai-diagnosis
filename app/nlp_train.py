"""
Advanced NLP training using the large merged dataset.
Uses TF-IDF (character + word ngrams) + Gradient Boosting for accuracy.
Run from the /app directory: python nlp_train.py
"""
import os, pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import LabelEncoder
import numpy as np


def train_nlp_model(save_path='../models/nlp_symptom_model.pkl'):
    # ── Load datasets ──────────────────────────────────────────────────────────
    sources = [
        '../datasets/large_symptom_dataset.csv',
        '../datasets/Symptom2Disease.csv',
    ]
    dfs = []
    for path in sources:
        if os.path.exists(path):
            df = pd.read_csv(path)
            if 'text' in df.columns and 'label' in df.columns:
                dfs.append(df[['text', 'label']].dropna())
                print(f"  Loaded {len(dfs[-1])} rows from {path}")

    if not dfs:
        print("No dataset found. Run build_dataset.py first.")
        return None

    df = pd.concat(dfs, ignore_index=True).drop_duplicates(subset='text')
    df['text'] = df['text'].str.lower().str.strip()
    X = df['text'].tolist()
    y = df['label'].tolist()
    print(f"\nTotal: {len(X)} samples | {len(set(y))} diseases")

    # ── Feature engineering: word + char ngrams ────────────────────────────────
    word_tfidf = TfidfVectorizer(
        analyzer='word',
        ngram_range=(1, 3),
        max_features=8000,
        stop_words='english',
        sublinear_tf=True,
    )
    char_tfidf = TfidfVectorizer(
        analyzer='char_wb',
        ngram_range=(3, 5),
        max_features=6000,
        sublinear_tf=True,
    )
    features = FeatureUnion([
        ('word', word_tfidf),
        ('char', char_tfidf),
    ])

    # ── Ensemble: Logistic Regression + LinearSVC + Random Forest ──────────────
    pipeline = Pipeline([
        ('features', features),
        ('clf', LogisticRegression(max_iter=2000, C=5.0, solver='lbfgs',
                                   class_weight='balanced')),
    ])

    # Cross-validation to report accuracy
    print("\nRunning 5-fold cross-validation...")
    scores = cross_val_score(pipeline, X, y, cv=5, scoring='accuracy', n_jobs=-1)
    print(f"Cross-val accuracy: {scores.mean():.3f} ± {scores.std():.3f}")

    # Final fit on all data
    pipeline.fit(X, y)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, 'wb') as f:
        pickle.dump(pipeline, f)
    print(f"\nModel saved to {save_path}")
    return pipeline


if __name__ == '__main__':
    print("=== Advanced Medical NLP Training ===")
    train_nlp_model()
