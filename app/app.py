import os
import torch
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from PIL import Image

from model import build_model
from gradcam import load_model_for_inference, predict_and_explain
from nlp_predict import SymptomPredictor
from medical_kb import get_disease_info

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = 'app/static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('results', exist_ok=True)

# ── Load models once at startup ──────────────────────────────────────────────
CLASS_NAMES = ['NORMAL', 'PNEUMONIA']
try:
    cnn_model, DEVICE = load_model_for_inference(
        build_model, model_path='../models/cnn_pneumonia.pth',
        num_classes=len(CLASS_NAMES)
    )
except FileNotFoundError:
    print("Warning: CNN model not found.")
    cnn_model, DEVICE = None, None

try:
    nlp_predictor = SymptomPredictor(model_path='../models/nlp_symptom_model.pkl')
    print(f"NLP model loaded. Supports {len(nlp_predictor.classes)} diseases.")
except FileNotFoundError:
    print("Warning: NLP model not found. Run nlp_train.py to generate it.")
    nlp_predictor = None


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return jsonify({"status": "MediAI API running"})


@app.route('/predict-xray', methods=['POST'])
def predict_xray():
    if not cnn_model:
        return jsonify({'error': 'CNN Model not trained yet.'}), 500
    if 'xray' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['xray']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file.'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    pil_image = Image.open(filepath)
    result = predict_and_explain(cnn_model, pil_image, CLASS_NAMES, DEVICE)

    kb = get_disease_info(result['predicted_class'])
    return jsonify({
        'mode': 'xray',
        'disease': result['predicted_class'],
        'confidence': result['confidence'],
        'all_probs': result['all_probs'],
        'heatmap': result['heatmap_b64'],
        'uploaded_image': filename,
        'triage': kb.get('triage', 'See Doctor'),
        'triage_color': kb.get('triage_color', 'orange'),
        'specialist': kb.get('specialist', 'General Physician'),
        'immediate_steps': kb.get('immediate_steps', []),
        'overview': kb.get('overview', ''),
    })


@app.route('/predict-symptoms', methods=['POST'])
def predict_symptoms():
    if not nlp_predictor:
        return jsonify({'error': 'NLP Model not trained. Run nlp_train.py first.'}), 500

    symptom_text = request.form.get('symptoms', '').strip()
    if len(symptom_text) < 5:
        return jsonify({'error': 'Please describe your symptoms in more detail.'}), 400

    result = nlp_predictor.predict(symptom_text)

    # Enrich with clinical knowledge base
    kb = get_disease_info(result['disease'])

    return jsonify({
        'mode': 'symptoms',
        'disease': result['disease'],
        'confidence': result['confidence'],
        'top3': result['top3'],
        'all_probs': result['all_probs'],
        'low_confidence': result['low_confidence'],
        'symptom_text': symptom_text,
        # Clinical KB
        'triage': kb.get('triage', 'See Doctor'),
        'triage_color': kb.get('triage_color', 'orange'),
        'specialist': kb.get('specialist', 'General Physician'),
        'immediate_steps': kb.get('immediate_steps', []),
        'risk_factors': kb.get('risk_factors', []),
        'overview': kb.get('overview', ''),
    })


@app.route('/diseases', methods=['GET'])
def list_diseases():
    """Return all supported diseases."""
    diseases = []
    if nlp_predictor:
        diseases = list(nlp_predictor.classes)
    return jsonify({'diseases': sorted(diseases), 'count': len(diseases)})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
