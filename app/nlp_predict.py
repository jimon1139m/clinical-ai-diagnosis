import pickle
import numpy as np


class SymptomPredictor:
    def __init__(self, model_path='../models/nlp_symptom_model.pkl'):
        with open(model_path, 'rb') as f:
            self.pipeline = pickle.load(f)
        self.classes = self.pipeline.classes_

    def predict(self, symptom_text: str):
        """
        Returns:
          - disease: top predicted disease
          - confidence: confidence %
          - top3: list of {disease, confidence} dicts
          - all_probs: full sorted probability dict
          - low_confidence: flag if top confidence < 50%
        """
        text = symptom_text.lower().strip()
        proba = self.pipeline.predict_proba([text])[0]

        top_idx = np.argsort(proba)[::-1]
        disease = self.classes[top_idx[0]]
        confidence = round(float(proba[top_idx[0]]) * 100, 1)

        top3 = [
            {"disease": self.classes[i], "confidence": round(float(proba[i]) * 100, 1)}
            for i in top_idx[:3]
        ]

        all_probs = {
            cls: round(float(p) * 100, 1)
            for cls, p in zip(self.classes, proba)
        }
        all_probs_sorted = dict(sorted(all_probs.items(), key=lambda x: x[1], reverse=True))

        return {
            'disease': disease,
            'confidence': confidence,
            'top3': top3,
            'all_probs': all_probs_sorted,
            'low_confidence': confidence < 50,
        }


if __name__ == '__main__':
    predictor = SymptomPredictor()
    tests = [
        "I have a severe crushing chest pain radiating to my left arm with sweating",
        "fever cough shortness of breath loss of taste and smell",
        "burning urination frequent urge to urinate cloudy urine",
        "throbbing one-sided headache with nausea and sensitivity to light",
        "I feel very sad, hopeless, no energy, can't sleep",
    ]
    for t in tests:
        r = predictor.predict(t)
        print(f"\nInput: {t}")
        print(f"  -> {r['disease']} ({r['confidence']}%)")
        print(f"     Top3: {r['top3']}")
