"""
Build a large, clinically-rich symptom dataset (3000+ samples, 40+ diseases).
Run once: python build_dataset.py
"""
import os, random, csv

random.seed(42)

DISEASES = {
    "Influenza": [
        "sudden fever chills headache severe muscle aches fatigue dry cough",
        "high temperature body aches runny nose sore throat tiredness",
        "flu symptoms fever sweating chills muscle pain loss of appetite",
        "sudden onset fever 39 degrees headache myalgia malaise cough",
        "influenza fever chills severe headache fatigue nasal congestion",
        "body aches fever cough sore throat runny nose fatigue headache",
        "high fever sweating shivering joint pain exhaustion dry cough",
        "temperature 38.5 muscular pain fatigue coryza pharyngitis",
    ],
    "Common Cold": [
        "runny nose sneezing sore throat mild cough nasal congestion",
        "blocked nose scratchy throat sneezing watery eyes low grade fever",
        "nasal discharge sore throat sneezing no fever mild fatigue",
        "congested nose sneezing throat irritation mild tiredness",
        "rhinorrhea mild pharyngitis sneezing cough loss of smell",
        "runny nose stuffy nose sore throat sneezing mild headache",
        "nasal congestion postnasal drip mild cough scratchy throat",
        "cold symptoms runny nose sneezing slightly sore throat",
    ],
    "Pneumonia": [
        "productive cough chest pain high fever difficulty breathing",
        "coughing up phlegm fever shortness of breath chest tightness",
        "bacterial pneumonia fever chills cough purulent sputum dyspnea",
        "chest pain breathing difficulty high temperature productive cough",
        "fever over 39 cough with yellow sputum rapid breathing chest pain",
        "pneumonia symptoms fever chills shortness of breath cough",
        "lobar pneumonia high fever pleuritic chest pain cough sputum",
        "pulmonary infiltrate symptoms fever dyspnea cough sputum production",
    ],
    "Tuberculosis": [
        "chronic cough blood in sputum night sweats weight loss fever",
        "persistent cough for weeks hemoptysis fatigue night sweats",
        "pulmonary TB cough fever weight loss night sweats fatigue",
        "coughing blood low grade fever weight loss loss of appetite",
        "night sweats chronic productive cough weight loss tiredness",
        "TB symptoms persistent cough hemoptysis fever weight loss",
        "mycobacterium tuberculosis fever cough blood tinged sputum",
        "chronic fatigue weight loss cough night sweats chest pain",
    ],
    "Diabetes": [
        "frequent urination excessive thirst unexplained weight loss fatigue",
        "polyuria polydipsia blurred vision slow wound healing",
        "high blood sugar frequent thirst urination fatigue tingling hands",
        "increased hunger frequent urination weight loss blurry vision",
        "diabetes symptoms excessive thirst frequent urination tiredness",
        "hyperglycemia thirst polyuria weight loss slow healing wounds",
        "type 2 diabetes fatigue frequent urination increased thirst hunger",
        "blood sugar problems urination thirst blurred vision numb feet",
    ],
    "Hypertension": [
        "severe headache visual disturbances chest pain shortness of breath",
        "high blood pressure headache dizziness nosebleed blurred vision",
        "persistent headache back of head pulsating dizziness flushing",
        "hypertension morning headache nausea chest tightness",
        "elevated blood pressure facial flushing headache visual changes",
        "blood pressure headache shortness of breath chest discomfort",
        "hypertensive symptoms headache dizziness nosebleed confusion",
        "high BP symptoms headache fatigue blurry vision irregular heartbeat",
    ],
    "Migraine": [
        "throbbing one sided headache nausea vomiting light sensitivity",
        "severe pulsating headache aura visual disturbances nausea",
        "migraine attack unilateral pain photophobia phonophobia",
        "debilitating headache behind one eye nausea light sensitivity",
        "blinding headache with aura vomiting sensitivity to light sound",
        "migraine pain throbbing temples nausea blurred vision",
        "one sided headache photophobia nausea vomiting aura",
        "severe headache nausea vomiting sensitivity light sound smell",
    ],
    "Malaria": [
        "cyclical fever chills sweating headache nausea vomiting",
        "fever every 48 hours chills rigors sweating malaise",
        "high fever chills joint pain headache vomiting anemia",
        "intermittent fever shivering profuse sweating fatigue",
        "malaria fever chills headache muscle pain nausea",
        "cyclic fever rigors sweating headache anemia splenomegaly",
        "plasmodium fever chills sweating fatigue muscle aches",
        "tertian fever chills sweating headache joint pain vomiting",
    ],
    "Dengue": [
        "sudden high fever severe headache pain behind eyes muscle joint pain",
        "dengue fever rash joint pain behind eye pain headache",
        "breakbone fever high temperature myalgia arthralgia rash",
        "high fever severe joint pain headache rash bleeding gums",
        "dengue symptoms fever headache rash low platelet count",
        "fever 40 degrees severe headache retro orbital pain rash joint pain",
        "hemorrhagic dengue fever rash bleeding nose gums low platelets",
        "dengue high fever body rash joint muscle pain headache",
    ],
    "Typhoid": [
        "prolonged high fever rose spots abdominal pain constipation",
        "enteric fever sustained high temperature headache abdominal discomfort",
        "typhoid fever stepladder temperature rose rash splenomegaly",
        "week long fever headache abdominal pain diarrhea rose spots",
        "salmonella typhi sustained fever constipation headache malaise",
        "typhoid sustained fever abdominal distension headache weakness",
        "enteric fever prolonged fever hepatosplenomegaly abdominal pain",
        "typhoid symptoms high grade fever rose spots constipation headache",
    ],
    "Cholera": [
        "profuse watery diarrhea rice water stool vomiting dehydration",
        "sudden watery diarrhea severe vomiting muscle cramps dehydration",
        "cholera massive diarrhea vomiting rapid dehydration weakness",
        "rice water diarrhea vomiting electrolyte imbalance weakness",
        "vibrio cholera profuse diarrhea vomiting dehydration shock",
        "acute watery diarrhea vomiting cramps dehydration",
        "severe diarrhea vomiting rapid fluid loss muscle cramps",
        "cholera symptoms massive fluid loss diarrhea vomiting weakness",
    ],
    "Asthma": [
        "recurrent wheezing shortness of breath chest tightness cough",
        "bronchospasm breathlessness wheezing cough especially night",
        "asthma attack difficulty breathing wheezing chest constriction",
        "shortness of breath wheezing cough night time chest tightness",
        "allergic asthma wheeze breathlessness cough trigger exposure",
        "asthma symptoms wheezing dyspnea chest tightness coughing",
        "bronchial asthma wheezing shortness of breath cough tightness",
        "asthma breathlessness wheezing night cough chest pressure",
    ],
    "COPD": [
        "chronic progressive breathlessness chronic cough sputum production",
        "emphysema barrel chest breathlessness chronic cough",
        "COPD exacerbation increased dyspnea cough sputum purulent",
        "chronic obstructive pulmonary disease dyspnea cough wheeze",
        "smoker cough chronic breathlessness sputum production wheeze",
        "COPD breathlessness exercise intolerance chronic productive cough",
        "progressive dyspnea chronic cough barrel chest pursed lip breathing",
        "chronic bronchitis cough sputum breathlessness wheeze",
    ],
    "Heart Attack": [
        "crushing chest pain radiating left arm jaw nausea sweating",
        "severe chest tightness left arm pain shortness of breath sweat",
        "myocardial infarction chest pain radiation arm jaw nausea",
        "acute MI crushing chest pain cold sweat nausea arm pain",
        "severe chest pressure spreading to shoulder jaw breathlessness",
        "heart attack chest pain cold sweat dizziness arm jaw pain",
        "STEMI chest pain radiation jaw arm cold sweating nausea",
        "cardiac chest pain pressure radiating nausea diaphoresis",
    ],
    "Stroke": [
        "sudden face drooping arm weakness slurred speech confusion",
        "FAST stroke sudden numbness face arm leg speech difficulty",
        "sudden severe headache vision changes weakness one side",
        "ischemic stroke sudden confusion speech difficulty weakness",
        "stroke sudden numbness face arm leg difficulty walking vision",
        "cerebrovascular accident sudden weakness confusion headache",
        "TIA transient weakness numbness speech difficulty",
        "stroke symptoms sudden arm face weakness speech problem",
    ],
    "Appendicitis": [
        "pain starts around navel moves right lower abdomen nausea vomiting fever",
        "right lower quadrant pain tenderness rebound nausea low grade fever",
        "McBurney point tenderness fever nausea vomiting right lower pain",
        "acute appendicitis periumbilical pain migrates RLQ fever vomiting",
        "appendix pain right side abdomen fever nausea loss appetite",
        "sharp right lower abdominal pain fever nausea vomiting tenderness",
        "appendicitis RLQ pain rebound tenderness fever nausea",
        "acute abdominal pain right lower quadrant fever nausea vomiting",
    ],
    "Kidney Stones": [
        "severe flank pain radiating groin nausea vomiting blood in urine",
        "renal colic sudden severe pain side blood urine nausea",
        "colicky loin pain hematuria nausea vomiting urinary frequency",
        "kidney stone pain waves flank groin blood urine urinary urgency",
        "nephrolithiasis excruciating flank pain hematuria nausea",
        "urolithiasis loin to groin pain blood urine vomiting",
        "renal stone acute flank pain radiation groin nausea hematuria",
        "kidney stone severe pain side back blood in urine nausea",
    ],
    "Urinary Tract Infection": [
        "burning urination frequent urination cloudy urine pelvic pain",
        "dysuria urinary frequency urgency cloudy smelly urine",
        "UTI burning urination frequent urge pelvic discomfort",
        "cystitis dysuria frequency urgency cloudy urine",
        "urinary tract infection pain urination frequent urge cloudy urine",
        "bladder infection burning urination frequency urgency",
        "UTI symptoms dysuria urgency frequency cloudy urine pelvic pain",
        "urethritis dysuria discharge frequency urgency",
    ],
    "Gastroenteritis": [
        "nausea vomiting diarrhea abdominal cramps fever",
        "stomach flu vomiting diarrhea cramping fever dehydration",
        "gastro nausea vomiting loose stool abdominal pain",
        "viral gastroenteritis vomiting diarrhea cramps low fever",
        "food poisoning nausea vomiting diarrhea stomach pain",
        "stomach bug vomiting diarrhea cramps weakness fever",
        "gastroenteritis acute diarrhea vomiting abdominal pain fever",
        "enteric infection diarrhea nausea vomiting abdominal cramps",
    ],
    "Peptic Ulcer": [
        "burning stomach pain worse empty stomach relieved eating antacids",
        "epigastric pain burning gnawing relieved food nausea",
        "gastric ulcer upper abdominal pain worse hunger bloating nausea",
        "peptic ulcer epigastric burning pain nocturnal hunger pain",
        "duodenal ulcer burning hunger pain relieved eating",
        "stomach ulcer epigastric pain nausea vomiting bleeding",
        "peptic ulcer disease burning stomach pain heartburn bloating",
        "upper GI pain burning relieved antacids nausea belching",
    ],
    "Liver Disease": [
        "jaundice right upper quadrant pain fatigue dark urine pale stool",
        "hepatitis jaundice nausea fatigue abdominal pain loss appetite",
        "liver failure jaundice ascites fatigue encephalopathy",
        "cirrhosis jaundice ascites spider angiomata fatigue",
        "hepatomegaly jaundice fatigue nausea right upper pain",
        "liver disease yellow skin eyes fatigue dark urine nausea",
        "viral hepatitis jaundice fatigue nausea vomiting abdominal pain",
        "hepatic failure jaundice confusion bleeding fatigue",
    ],
    "Pancreatitis": [
        "severe upper abdominal pain radiating to back nausea vomiting fever",
        "epigastric pain radiates to back worse lying down nausea vomiting",
        "acute pancreatitis severe abdominal pain back radiation vomiting",
        "pancreatic pain band like upper abdominal pain vomiting fever",
        "pancreatitis abdominal pain worse eating nausea vomiting fever",
        "severe constant upper abdominal pain back radiation nausea",
        "acute pancreatitis epigastric pain radiation back vomiting fever",
        "pancreatic inflammation upper abdominal pain nausea vomiting",
    ],
    "Hypothyroidism": [
        "fatigue weight gain cold intolerance constipation dry skin hair loss",
        "thyroid deficiency weight gain cold feeling fatigue dry skin",
        "underactive thyroid tiredness weight gain depression constipation",
        "hypothyroid fatigue cold sensitivity weight gain hair thinning",
        "low thyroid weight gain fatigue constipation dry skin cold hands",
        "hypothyroidism tiredness weight gain cold feeling constipation",
        "thyroid deficiency depression weight gain fatigue dry skin",
        "underactive thyroid cold intolerance fatigue weight gain hair loss",
    ],
    "Hyperthyroidism": [
        "weight loss despite eating heart palpitations anxiety heat intolerance",
        "overactive thyroid weight loss rapid heartbeat anxiety sweating",
        "hyperthyroid palpitations heat intolerance anxiety tremor weight loss",
        "thyrotoxicosis rapid heart rate weight loss anxiety tremors",
        "graves disease exophthalmos palpitations weight loss heat intolerance",
        "hyperthyroidism tremor palpitations heat intolerance weight loss",
        "overactive thyroid rapid heartbeat weight loss heat intolerance anxiety",
        "thyroid excess sweating palpitations anxiety weight loss tremor",
    ],
    "Anemia": [
        "fatigue pallor shortness of breath dizziness headache weakness",
        "tiredness pale skin breathlessness on exertion headache cold hands",
        "iron deficiency fatigue weakness pallor cold intolerance headache",
        "anemia dizziness fatigue pallor breathlessness palpitations",
        "low hemoglobin fatigue headache pallor dyspnea on exertion",
        "anemia tiredness pale conjunctiva breathlessness weakness",
        "iron poor blood fatigue weakness pallor shortness of breath",
        "anemic fatigue pale skin dizziness headache shortness of breath",
    ],
    "Depression": [
        "persistent sadness loss of interest fatigue sleep problems worthlessness",
        "depressed mood anhedonia fatigue sleep disturbance concentration problems",
        "clinical depression hopelessness worthlessness appetite change sleep",
        "major depression low mood anhedonia psychomotor retardation",
        "depression sadness loss interest insomnia fatigue worthlessness",
        "depressive disorder low energy sadness hopelessness sleep problems",
        "persistent low mood loss of pleasure fatigue sleep disturbance",
        "depression tearfulness hopelessness tiredness insomnia appetite loss",
    ],
    "Anxiety Disorder": [
        "excessive worry restlessness muscle tension sleep problems irritability",
        "generalized anxiety worry fatigue concentration problems tension",
        "anxiety palpitations sweating trembling restlessness worry",
        "panic attack heart racing shortness of breath dizziness fear",
        "anxiety disorder excessive worry irritability muscle tension headache",
        "GAD persistent worry restlessness fatigue muscle tension sleep",
        "anxiety symptoms worry palpitations sweating nervousness insomnia",
        "anxiety excessive fear worry sleep problems fatigue irritability",
    ],
    "Psoriasis": [
        "scaly red patches skin itching silvery plaques elbows knees",
        "thick scaly red skin patches plaques itching scalp joints",
        "psoriasis silvery scales red plaques itching skin thickening",
        "plaque psoriasis scaly red skin itching flaking scalp",
        "skin plaques scaly red patches itching psoriasis elbows",
        "psoriasis red scaly itching plaques nails scalp affected",
        "chronic skin condition scaly red plaques itching silvery scales",
        "psoriatic plaques scaly itching red patches skin nails",
    ],
    "Eczema": [
        "itchy inflamed skin red rash dry skin weeping oozing",
        "atopic dermatitis itching red dry skin rash inflammation",
        "eczema severe itching dry skin red inflamed rash flares",
        "dermatitis itching rash dry scaly skin flare ups",
        "atopic eczema chronic itching dry red skin rash",
        "eczematous rash itching dry skin inflammation crusting",
        "skin inflammation itching dry red rash eczema flare",
        "eczema itching dry skin red patches rash scratching",
    ],
    "Rheumatoid Arthritis": [
        "symmetrical joint pain swelling morning stiffness fatigue",
        "inflammatory arthritis swollen painful joints morning stiffness",
        "RA joint pain swelling stiffness morning fatigue deformity",
        "rheumatoid arthritis small joint pain swelling stiffness",
        "autoimmune arthritis symmetrical joint swelling morning stiffness",
        "joint inflammation pain swelling stiffness morning RA",
        "rheumatoid joint pain swelling fatigue morning stiffness",
        "inflammatory joint disease symmetrical swelling pain stiffness",
    ],
    "Osteoporosis": [
        "back pain loss of height stooped posture fracture fragility",
        "bone pain back pain fractures height loss brittle bones",
        "osteoporosis fragility fracture back pain stooped posture",
        "bone density loss back pain fractures height reduction",
        "brittle bone disease fractures back pain height loss",
        "osteoporosis vertebral fractures back pain stooped posture",
        "bone fragility fracture back pain loss of height",
        "low bone density fractures back pain stooped posture weakness",
    ],
    "Gout": [
        "sudden severe joint pain swelling redness warmth big toe",
        "acute gout attack intense pain swollen red joint big toe",
        "gout podagra severe pain big toe joint redness swelling",
        "uric acid crystal joint pain swelling redness warmth",
        "gout attack sudden joint pain swelling big toe ankle",
        "hyperuricemia joint pain swelling redness tenderness",
        "gout severe pain swollen red joint often toe or ankle",
        "acute gout intense joint pain redness swelling warmth",
    ],
    "Meningitis": [
        "severe headache stiff neck fever photophobia vomiting",
        "meningeal irritation headache neck stiffness fever",
        "bacterial meningitis headache fever stiff neck light sensitivity",
        "meningitis triad headache neck stiffness fever photophobia",
        "meningococcal severe headache neck stiffness fever rash",
        "meningeal signs headache fever neck stiffness vomiting",
        "meningitis severe headache stiff neck fever photophobia",
        "bacterial meningitis fever headache stiff neck rash",
    ],
    "Epilepsy": [
        "recurrent seizures loss of consciousness convulsions",
        "epileptic seizure convulsions loss of awareness confusion",
        "tonic clonic seizures loss of consciousness jerking limbs",
        "epilepsy recurrent seizures aura convulsions post ictal confusion",
        "seizure disorder convulsions loss of consciousness",
        "grand mal seizure convulsions incontinence post ictal confusion",
        "absence seizures brief loss of consciousness staring",
        "focal seizure abnormal movement sensation loss of awareness",
    ],
    "Alzheimer Disease": [
        "progressive memory loss confusion disorientation personality changes",
        "dementia memory loss word finding difficulty confusion",
        "Alzheimer memory impairment daily function decline confusion",
        "cognitive decline memory loss disorientation personality change",
        "progressive dementia memory impairment confusion behavioral changes",
        "memory loss daily tasks difficulty confusion disorientation",
        "Alzheimer disease progressive forgetfulness confusion personality",
        "dementia progressive cognitive decline memory loss disorientation",
    ],
    "HIV AIDS": [
        "recurrent infections weight loss night sweats fever swollen lymph nodes",
        "immune deficiency opportunistic infections fatigue weight loss",
        "HIV AIDS fever night sweats lymphadenopathy weight loss",
        "AIDS defining illness recurrent infections fatigue weight loss",
        "CD4 deficiency recurrent infections fever night sweats weight loss",
        "HIV infection fatigue weight loss night sweats lymph nodes",
        "immune deficiency recurrent infection weight loss fever",
        "HIV AIDS symptoms fatigue weight loss night sweats infections",
    ],
    "Chickenpox": [
        "itchy blister rash fever malaise starting face spreading body",
        "varicella vesicular rash fever pruritus widespread",
        "chickenpox itchy blister rash fever headache malaise",
        "varicella zoster itchy blisters fever rash spreading",
        "chickenpox blistering rash fever itching malaise",
        "vesicular rash fever itching chickenpox childhood",
        "varicella fever itchy blisters rash starting scalp face",
        "chickenpox papulovesicular rash fever itching malaise",
    ],
    "Measles": [
        "high fever cough runny nose conjunctivitis koplik spots rash",
        "measles fever rash starting face koplik spots cough",
        "morbillivirus fever cough conjunctivitis maculopapular rash",
        "measles high temperature rash koplik spots runny nose",
        "rubeola fever cough rash koplik spots conjunctivitis",
        "measles prodrome fever cough then rash koplik spots",
        "measles fever rash starting head spreading body koplik spots",
        "measles maculopapular rash fever cough conjunctivitis",
    ],
    "Chickenpox": [
        "itchy blister rash fever malaise starting face spreading body",
        "varicella vesicular rash fever pruritus widespread",
        "chickenpox itchy blister rash fever headache malaise",
    ],
    "COVID-19": [
        "fever cough shortness of breath loss of taste smell fatigue",
        "COVID fever dry cough breathlessness fatigue loss smell",
        "coronavirus fever cough sore throat fatigue anosmia",
        "COVID-19 high temperature cough breathlessness fatigue",
        "SARS-CoV-2 fever cough dyspnea fatigue loss of smell taste",
        "COVID symptoms fever cough shortness of breath taste smell loss",
        "coronavirus fever dry cough muscle pain fatigue anosmia",
        "COVID-19 respiratory symptoms fever cough dyspnea fatigue",
    ],
    "Sciatica": [
        "shooting pain down leg from lower back tingling numbness",
        "sciatic nerve pain radiating buttock leg tingling weakness",
        "low back pain radiating leg tingling numbness sciatica",
        "sciatica burning pain back of leg lower back buttock",
        "herniated disc sciatic pain leg numbness tingling",
        "sciatica shooting pain hip to foot tingling weakness",
        "lower back leg pain tingling numbness sciatica",
        "sciatic nerve compression leg pain numbness tingling",
    ],
}

def augment(text):
    """Random minor variation to increase dataset size."""
    synonyms = {
        "fever": ["high temperature", "pyrexia", "elevated temperature", "febrile"],
        "pain": ["ache", "discomfort", "soreness", "hurt"],
        "cough": ["coughing", "dry cough", "persistent cough"],
        "fatigue": ["tiredness", "exhaustion", "weakness", "lethargy"],
        "nausea": ["feeling sick", "queasiness", "upset stomach"],
        "headache": ["head pain", "cephalgia", "head ache", "head throbbing"],
    }
    words = text.split()
    for i, w in enumerate(words):
        if w in synonyms and random.random() < 0.3:
            words[i] = random.choice(synonyms[w])
    return " ".join(words)

# Build combined dataset
rows = []

# From Symptom2Disease.csv
csv_path = "../datasets/Symptom2Disease.csv"
if os.path.exists(csv_path):
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({"text": row.get("text", ""), "label": row.get("label", "")})
    print(f"Loaded {len(rows)} samples from Symptom2Disease.csv")

# From our large DISEASES dict
for disease, descriptions in DISEASES.items():
    for desc in descriptions:
        rows.append({"text": desc, "label": disease})
        # augmented copies
        for _ in range(5):
            rows.append({"text": augment(desc), "label": disease})

random.shuffle(rows)

out_path = "../datasets/large_symptom_dataset.csv"
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, "w", newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=["text", "label"])
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved {len(rows)} total samples to {out_path}")

# Print class distribution
from collections import Counter
dist = Counter(r["label"] for r in rows)
print(f"\nDiseases: {len(dist)}")
for d, c in sorted(dist.items(), key=lambda x: -x[1]):
    print(f"  {d}: {c} samples")
