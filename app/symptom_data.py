import pandas as pd

# Expand this list for better accuracy — minimum 10 examples per disease
SYMPTOM_DATA = [
    # Pneumonia
    ("fever high temperature chest pain cough breathing difficulty", "Pneumonia"),
    ("chest pain cough sputum fever breathless", "Pneumonia"),
    ("difficulty breathing sharp chest pain chills", "Pneumonia"),
    ("productive cough fever fatigue chest tightness", "Pneumonia"),
    ("shortness of breath cough mucus high fever sweating", "Pneumonia"),

    # Tuberculosis
    ("persistent cough blood night sweats weight loss fatigue", "Tuberculosis"),
    ("coughing blood loss of appetite fever weeks", "Tuberculosis"),
    ("chronic cough more than 3 weeks weakness night sweats", "Tuberculosis"),
    ("hemoptysis weight loss low grade fever fatigue", "Tuberculosis"),

    # Skin Disease
    ("rash itching red patches skin scaling dry", "Skin Disease"),
    ("skin lesion dark spot growing mole changing", "Skin Disease"),
    ("itchy rash blisters skin inflammation redness", "Skin Disease"),
    ("dry scaly patches skin peeling itching eczema", "Skin Disease"),

    # Common Cold
    ("runny nose sneezing sore throat mild fever", "Common Cold"),
    ("nasal congestion cough headache body ache mild temperature", "Common Cold"),

    # COVID-19
    ("fever dry cough loss of taste smell fatigue", "COVID-19"),
    ("body ache headache sore throat breathing difficulty covid", "COVID-19"),

    # Dengue
    ("high fever severe headache pain behind eyes joint pain rash", "Dengue"),
    ("dengue fever mosquito bite platelet drop", "Dengue"),

    # Malaria
    ("cyclical fever chills sweating malaria mosquito", "Malaria"),
    ("high fever shivering headache vomiting tropical", "Malaria"),
]

def get_dataframe():
    df = pd.DataFrame(SYMPTOM_DATA, columns=['symptoms', 'disease'])
    return df
