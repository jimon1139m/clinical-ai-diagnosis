# 🏥 Clinical AI Diagnosis System

A **clinical-grade AI-powered medical diagnosis system** that combines deep learning (CNN) for medical image analysis with advanced NLP (TF-IDF + Gradient Boosting) for symptom-based disease prediction.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🧠 **NLP Symptom Analysis** | TF-IDF vectorizer + Gradient Boosting classifier trained on 1890+ samples across 40+ diseases |
| 🫁 **Pneumonia Detection (CNN)** | PyTorch CNN with Grad-CAM heatmap visualization for X-ray analysis |
| 📚 **Medical Knowledge Base** | Actionable clinical triage, specialist recommendations & immediate care steps |
| 🎨 **Premium Cinematic UI** | Glassmorphism design with smooth micro-animations |
| 🔗 **Decoupled API Architecture** | Flask REST API backend + modern Vite/React frontend |

---

## 🗂️ Project Structure

```
medical_ai_project/
├── app/
│   ├── app.py              # Flask API server & routes
│   ├── model.py            # CNN model definition (PyTorch)
│   ├── train.py            # CNN training script
│   ├── nlp_predict.py      # NLP inference engine
│   ├── nlp_train.py        # NLP model training
│   ├── gradcam.py          # Grad-CAM heatmap generation
│   ├── medical_kb.py       # Medical knowledge base
│   ├── data_loader.py      # Dataset loading utilities
│   ├── build_dataset.py    # Dataset construction pipeline
│   ├── symptom_data.py     # Symptom vocabulary & mappings
│   ├── templates/          # Jinja2 HTML templates
│   └── static/             # CSS, JS, images
├── frontend/               # Vite + React frontend
├── models/                 # Trained model weights (see below)
├── datasets/               # Training data (see below)
├── requirements.txt        # Python dependencies
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/jimon1139m/clinical-ai-diagnosis.git
cd clinical-ai-diagnosis
```

### 2. Create & Activate Virtual Environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download Model Weights
The trained model files are **not tracked in Git** due to size. Download them separately:

| File | Description |
|---|---|
| `models/cnn_pneumonia.pth` | CNN weights for pneumonia X-ray detection (~94 MB) |
| `models/nlp_symptom_model.pkl` | NLP Gradient Boosting model (~17 MB) |

> Place downloaded files in the `models/` directory before running.

### 5. Run the Application
```bash
cd app
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🧪 Model Training

**Retrain the NLP model:**
```bash
python app/nlp_train.py
```

**Retrain the CNN model:**
```bash
python app/train.py
```

---

## 🛠️ Tech Stack

- **Backend:** Python 3.11, Flask, PyTorch, scikit-learn
- **NLP:** TF-IDF Vectorizer, Gradient Boosting Classifier
- **CV:** PyTorch CNN, OpenCV, Grad-CAM
- **Frontend:** HTML5, CSS3 (Glassmorphism), JavaScript, Vite
- **Data:** 1890+ clinical samples, 40+ disease categories

---

## 📸 Screenshots

> _Coming soon_

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Author

**Jimon** — [@jimon1139m](https://github.com/jimon1139m)
