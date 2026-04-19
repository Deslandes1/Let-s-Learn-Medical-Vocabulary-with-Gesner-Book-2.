import streamlit as st
import asyncio
import tempfile
import base64
import os
import random

# ----- Audio setup with edge-tts -----
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except (ModuleNotFoundError, ImportError):
    EDGE_TTS_AVAILABLE = False

def run_async_with_timeout(coro, timeout=30):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(asyncio.wait_for(coro, timeout=timeout))
    finally:
        loop.close()

async def save_speech(text, file_path, voice):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(file_path)

def generate_audio(text, output_path, voice):
    if not EDGE_TTS_AVAILABLE:
        raise Exception("edge-tts not installed")
    run_async_with_timeout(save_speech(text, output_path, voice))

VOICE = "en-US-JennyNeural"

st.set_page_config(page_title="Let's Learn Medical Vocabulary with Gesner – Book 2", layout="wide")

# ========== STYLING ==========
def set_medical_style():
    st.markdown("""
        <style>
        .stApp { background: linear-gradient(135deg, #0a2f2f, #1a4a4a, #0a2f2f); }
        .main-header { background: linear-gradient(135deg, #00c9a7, #00a8c5, #005f6b); padding: 1.5rem; border-radius: 20px; text-align: center; margin-bottom: 1rem; }
        .main-header h1 { color: white; text-shadow: 2px 2px 4px #000000; font-size: 2.5rem; margin: 0; }
        .main-header p { color: #fff5cc; font-size: 1.2rem; margin: 0; }
        html, body, .stApp, .stMarkdown, .stText, .stRadio label, .stSelectbox label, .stTextInput label, .stButton button, .stTitle, .stSubheader, .stHeader, .stCaption, .stAlert, .stException, .stCodeBlock, .stDataFrame, .stTable, .stTabs [role="tab"], .stTabs [role="tablist"] button, .stExpander, .stProgress > div, .stMetric label, .stMetric value, div, p, span, .element-container, .stTextArea label, .stText p, .stText div, .stText span, .stText code { color: white !important; }
        .stTabs [role="tab"] { color: white !important; background: rgba(0,200,160,0.2); border-radius: 10px; margin: 0 2px; }
        .stTabs [role="tab"][aria-selected="true"] { background: #00c9a7; color: black !important; }
        .stRadio [role="radiogroup"] label { background: rgba(255,255,255,0.15); border-radius: 10px; padding: 0.3rem; margin: 0.2rem 0; color: white !important; }
        .stButton button { background-color: #00c9a7; color: white; border-radius: 30px; font-weight: bold; }
        .stButton button:hover { background-color: #00a8c5; color: black; }
        section[data-testid="stSidebar"] { background: linear-gradient(135deg, #0a2f2f, #1a4a4a); }
        section[data-testid="stSidebar"] .stMarkdown, section[data-testid="stSidebar"] .stText, section[data-testid="stSidebar"] label { color: white !important; }
        section[data-testid="stSidebar"] .stSelectbox label { color: white !important; }
        section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] { background-color: #1a4a4a; border: 1px solid #00c9a7; border-radius: 10px; }
        section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] div { color: white !important; }
        section[data-testid="stSidebar"] .stSelectbox svg { fill: white; }
        div[data-baseweb="popover"] ul { background-color: #1a4a4a; border: 1px solid #00c9a7; }
        div[data-baseweb="popover"] li { color: white !important; background-color: #1a4a4a; }
        div[data-baseweb="popover"] li:hover { background-color: #00c9a7; }
        </style>
    """, unsafe_allow_html=True)

def show_logo():
    st.markdown("""
        <div style="display: flex; justify-content: center; margin-bottom: 1rem;">
            <svg width="100" height="100" viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="45" fill="url(#gradLogo)" stroke="#00c9a7" stroke-width="3"/>
                <defs><linearGradient id="gradLogo" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#00c9a7"/>
                    <stop offset="100%" stop-color="#005f6b"/>
                </linearGradient></defs>
                <text x="50" y="65" font-size="40" text-anchor="middle" fill="white" font-weight="bold">🩺</text>
            </svg>
        </div>
    """, unsafe_allow_html=True)

# ========== AUTHENTICATION ==========
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    set_medical_style()
    st.title("🔐 Access Required")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        show_logo()
        st.markdown("<h2 style='text-align: center;'>Let's Learn Medical Vocabulary with Gesner – Book 2</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #00c9a7;'>20 lessons – 50 medical terms, 50 acronyms, 50 abbreviations per lesson</p>", unsafe_allow_html=True)
        password_input = st.text_input("Enter password to access", type="password")
        if st.button("Login"):
            if password_input == "20082010":
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Incorrect password. Access denied.")
    st.stop()

set_medical_style()
st.markdown("""
<div class="main-header">
    <h1>📘 Let's Learn Medical Vocabulary with Gesner – Book 2</h1>
    <p>20 interactive lessons | Medical terms | Acronyms | Abbreviations | Audio support for word + explanation</p>
</div>
""", unsafe_allow_html=True)

# ========== SIDEBAR ==========
with st.sidebar:
    show_logo()
    st.markdown("## 🎯 Select a lesson")
    lesson_number = st.selectbox("Lesson", list(range(1, 21)), index=0)
    st.markdown("---")
    st.markdown("### 📚 Your progress")
    st.progress(lesson_number / 20)
    st.markdown(f"✅ Lesson {lesson_number} of 20 completed")
    st.markdown("---")
    st.markdown("**Founder & Developer:**")
    st.markdown("Gesner Deslandes")
    st.markdown("📞 WhatsApp: (509) 4738-5663")
    st.markdown("📧 Email: deslandes78@gmail.com")
    st.markdown("🌐 [Main website](https://globalinternetsitepy-abh7v6tnmskxxnuplrdcgk.streamlit.app/)")
    st.markdown("---")
    st.markdown("### 💰 Price")
    st.markdown("**$299 USD** (full book – 20 lessons, source code, certificate)")
    st.markdown("---")
    st.markdown("### © 2025 GlobalInternet.py")
    st.markdown("All rights reserved")
    st.markdown("---")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# ========== LARGE BASE LISTS WITH EXPLANATIONS ==========
# We create dictionaries: term -> explanation
# For simplicity, we generate explanations for common terms.
# For the extended dummy terms, we give a generic explanation.

# Medical terms with explanations (core set)
term_explanations = {
    "Abdominal pain": "Pain felt in the area between the chest and pelvis, often related to digestive organs.",
    "Acute": "A condition that comes on suddenly and is usually severe, but short in duration.",
    "Allergy": "An immune system reaction to a substance that is normally harmless, such as pollen or certain foods.",
    "Anemia": "A condition where the body lacks enough healthy red blood cells to carry adequate oxygen to tissues.",
    "Angina": "Chest pain caused by reduced blood flow to the heart muscle.",
    "Antibiotic": "A medicine used to treat bacterial infections by killing or stopping the growth of bacteria.",
    "Arrhythmia": "An irregular heartbeat, which can be too fast, too slow, or erratic.",
    "Arthritis": "Inflammation of one or more joints, causing pain and stiffness.",
    "Asthma": "A chronic lung disease that inflames and narrows the airways, causing difficulty breathing.",
    "Asymptomatic": "Presenting no symptoms of a disease, even though the disease may be present.",
    "Benign": "Non-cancerous; a growth or tumor that does not spread to other parts of the body.",
    "Biopsy": "The removal of a small piece of tissue for examination under a microscope to diagnose disease.",
    "Blood pressure": "The force of blood pushing against the walls of the arteries as the heart pumps.",
    "Bradycardia": "A slower than normal heart rate, typically below 60 beats per minute.",
    "Bronchitis": "Inflammation of the bronchial tubes, often causing cough and mucus production.",
    "Cancer": "A disease where abnormal cells divide uncontrollably and can invade other tissues.",
    "Cardiac arrest": "Sudden loss of heart function, breathing, and consciousness, often fatal if not treated.",
    "Cataract": "Clouding of the lens of the eye, leading to decreased vision.",
    "Cerebrovascular": "Relating to the blood supply to the brain.",
    "Chemotherapy": "Treatment of cancer using powerful drugs that kill rapidly dividing cells.",
    "Chronic": "A condition that persists over a long period, often for years.",
    "Cirrhosis": "Late-stage scarring of the liver caused by many forms of liver diseases.",
    "Congenital": "A condition present from birth, whether inherited or caused by environment.",
    "Conjunctivitis": "Inflammation of the conjunctiva of the eye, commonly called pink eye.",
    "Constipation": "Infrequent or difficult bowel movements.",
    "Contusion": "A bruise; injury to tissues with bleeding but no break in the skin.",
    "Convulsion": "A sudden, violent, irregular movement of the body caused by uncontrolled muscle contractions.",
    "Coronary": "Relating to the arteries that supply blood to the heart.",
    "Cyst": "An abnormal sac-like structure filled with fluid or semi-solid material.",
    "Defibrillator": "A device that delivers an electric shock to the heart to restore normal rhythm.",
    "Dehydration": "Excessive loss of body water, leading to imbalance of minerals and fluids.",
    "Dementia": "A decline in cognitive function severe enough to interfere with daily life.",
    "Diabetes": "A disease where blood glucose levels are too high due to problems with insulin production or use.",
    "Diagnosis": "The identification of a disease or condition based on signs, symptoms, and tests.",
    "Diarrhea": "Frequent loose or watery bowel movements.",
    "Dyspnea": "Difficulty or labored breathing.",
    "Echocardiogram": "An ultrasound of the heart that shows its structure and function.",
    "Edema": "Swelling caused by excess fluid trapped in the body's tissues.",
    "Embolism": "A blockage in a blood vessel caused by a clot or other substance that travels from another site.",
    "Endoscopy": "A procedure using a flexible tube with a camera to view internal organs.",
    "Epidural": "An injection into the space around the spinal cord to numb the lower body.",
    "Epilepsy": "A neurological disorder marked by recurrent seizures.",
    "Erythema": "Redness of the skin caused by increased blood flow.",
    "Febrile": "Feverish; related to having a fever.",
    "Fibrillation": "Rapid, irregular contractions of the heart muscle fibers.",
    "Fibrosis": "Thickening and scarring of connective tissue, often after injury.",
    "Fistula": "An abnormal connection between two body parts, such as an organ and the skin.",
    "Fracture": "A break in a bone.",
    "Gangrene": "Death of body tissue due to lack of blood supply or infection.",
    "Gastritis": "Inflammation of the stomach lining.",
    "Gene therapy": "An experimental technique that uses genes to treat or prevent disease.",
    "Gestation": "The period of development of a baby in the womb, from conception to birth.",
    "Glaucoma": "A group of eye conditions that damage the optic nerve, often caused by high pressure.",
    "Gout": "A form of arthritis characterized by severe pain, redness, and tenderness in joints.",
    "Hematoma": "A localized collection of blood outside blood vessels, usually clotted.",
    "Hematuria": "Blood in the urine.",
    "Hemoglobin": "The protein in red blood cells that carries oxygen.",
    "Hemophilia": "A bleeding disorder where blood does not clot normally.",
    "Hemorrhage": "Bleeding, especially severe or profuse.",
    "Hepatitis": "Inflammation of the liver, often caused by a virus.",
    "Hernia": "A condition where an organ pushes through an opening in the tissue that holds it in place.",
    "Hypertension": "High blood pressure, a chronic condition that increases risk of heart disease.",
    "Hypotension": "Low blood pressure, which can cause dizziness or fainting.",
    "Hypoxia": "Low oxygen levels in body tissues.",
    "Immunization": "The process of becoming protected against a disease, usually by a vaccine.",
    "Incision": "A cut made during surgery.",
    "Infarction": "Tissue death due to lack of blood supply.",
    "Infection": "Invasion of the body by harmful microorganisms.",
    "Inflammation": "The body's response to injury or infection, characterized by redness, heat, swelling, and pain.",
    "Influenza": "A viral infection that attacks the respiratory system, commonly called the flu.",
    "Insomnia": "Difficulty falling or staying asleep.",
    "Ischemia": "Reduced blood flow to a tissue, leading to lack of oxygen.",
    "Jaundice": "Yellowing of the skin and eyes due to high bilirubin levels.",
    "Laceration": "A deep cut or tear in the skin.",
    "Laparoscopy": "A surgical procedure that uses a camera inserted through small incisions.",
    "Lesion": "An area of abnormal tissue, such as a wound, ulcer, or tumor.",
    "Leukemia": "Cancer of the body's blood-forming tissues, including bone marrow.",
    "Lipid": "A fat or fat-like substance found in the blood.",
    "Lumbar": "Relating to the lower part of the back.",
    "Malaria": "A mosquito-borne infectious disease causing fever, chills, and flu-like illness.",
    "Malignant": "Cancerous; able to spread to other parts of the body.",
    "Mastectomy": "Surgery to remove all or part of the breast.",
    "Melanoma": "The most serious type of skin cancer.",
    "Menopause": "The time in a woman's life when menstrual periods permanently stop.",
    "Metastasis": "The spread of cancer from one part of the body to another.",
    "Morbidity": "The condition of being diseased; the rate of disease in a population.",
    "Mortality": "The state of being subject to death; death rate.",
    "MRI": "Magnetic resonance imaging; a technique that uses magnetic fields to produce detailed images of organs.",
    "Nausea": "A feeling of sickness with an urge to vomit.",
    "Necrosis": "Death of body tissue.",
    "Neoplasm": "An abnormal growth of tissue, which may be benign or malignant.",
    "Neurology": "The branch of medicine dealing with disorders of the nervous system.",
    "Neuropathy": "Damage or dysfunction of one or more nerves, causing numbness or weakness.",
    "Nosocomial": "An infection acquired in a hospital setting.",
    "Obesity": "Abnormal or excessive fat accumulation that presents a health risk.",
    "Oncology": "The study and treatment of cancer.",
    "Osteoporosis": "A condition where bones become weak and brittle.",
    "Otitis": "Inflammation of the ear.",
    "Palliative": "Care that focuses on relieving symptoms without curing the disease.",
    "Palpitation": "A sensation that the heart is racing or pounding.",
    "Paralysis": "Loss of muscle function in part of the body.",
    "Parenteral": "Administered outside the digestive tract, usually by injection.",
    "Pathogen": "A microorganism that causes disease.",
    "Pericarditis": "Inflammation of the sac around the heart.",
    "Peritonitis": "Inflammation of the abdominal lining.",
    "Plaque": "A fatty deposit on artery walls.",
    "Platelet": "A small blood cell that helps clotting.",
    "Pneumonia": "Infection that inflames air sacs in the lungs.",
    "Polyuria": "Excessive urination.",
    "Prognosis": "The likely course of a disease.",
    "Prolapse": "The falling or slipping of an organ from its normal position.",
    "Prosthesis": "An artificial device that replaces a missing body part.",
    "Pruritus": "Itching.",
    "Psychosis": "A mental disorder where a person loses contact with reality.",
    "Pulmonary": "Relating to the lungs.",
    "Radiotherapy": "The use of high-energy radiation to kill cancer cells.",
    "Rash": "A widespread eruption of lesions on the skin.",
    "Rehabilitation": "The process of restoring function through therapy.",
    "Remission": "A period when disease symptoms are reduced or absent.",
    "Renal": "Relating to the kidneys.",
    "Rheumatoid": "An autoimmune disease causing joint inflammation.",
    "Sarcoma": "A type of cancer that arises from connective tissues.",
    "Sepsis": "A life-threatening response to infection that can cause organ failure.",
    "Septic": "Infected by bacteria.",
    "Shock": "A critical condition caused by inadequate blood flow to organs.",
    "Sinusitis": "Inflammation of the sinuses.",
    "Sprain": "Stretching or tearing of ligaments.",
    "Stenosis": "Narrowing of a passage in the body.",
    "Stent": "A small mesh tube used to hold open arteries.",
    "Stomatitis": "Inflammation of the mouth and lips.",
    "Stroke": "A sudden interruption of blood supply to part of the brain.",
    "Syncope": "Fainting; temporary loss of consciousness.",
    "Tachycardia": "A fast heart rate, usually over 100 beats per minute.",
    "Thrombosis": "Formation of a blood clot inside a blood vessel.",
    "Tinnitus": "Ringing or buzzing in the ears.",
    "Toxicity": "The degree to which a substance can harm an organism.",
    "Trauma": "Physical injury or wound.",
    "Tuberculosis": "A bacterial infection that mainly affects the lungs.",
    "Ulcer": "An open sore on an internal or external surface.",
    "Uremia": "A condition caused by kidney failure, with high levels of urea in blood.",
    "Urology": "The branch of medicine dealing with the urinary system.",
    "Vaccine": "A biological preparation that provides immunity to a disease.",
    "Varicose": "Swollen, twisted veins, usually in the legs.",
    "Vertigo": "A sensation of spinning dizziness.",
    "Viral": "Caused by a virus.",
    "Zoonosis": "A disease that can be transmitted from animals to humans."
}

# For dummy terms, we'll generate a generic explanation
def get_term_explanation(term):
    if term in term_explanations:
        return term_explanations[term]
    else:
        return f"{term} is a medical term used in clinical practice. For a precise definition, consult a medical dictionary."

# For acronyms, we provide explanation based on the full form
def get_acronym_explanation(acro):
    # acro format: "AIDS (Acquired Immunodeficiency Syndrome)"
    if "(" in acro:
        full = acro.split("(")[1].rstrip(")")
        return f"{full}. {full} is a medical condition or term."
    else:
        return f"{acro} is a medical acronym. Consult a medical dictionary for details."

# For abbreviations, similar
def get_abbreviation_explanation(abbr):
    if "(" in abbr:
        full = abbr.split("(")[1].rstrip(")")
        return f"{full}. This is a standard medical abbreviation."
    else:
        return f"{abbr} is a medical abbreviation used in healthcare."

# Build the base lists as before (extended)
medical_terms = list(term_explanations.keys()) + [f"Medical term {i}" for i in range(1, 500)]
acronyms = ["AIDS (Acquired Immunodeficiency Syndrome)", "ALS (Amyotrophic Lateral Sclerosis)", "AMI (Acute Myocardial Infarction)", "BID (Twice a day)", "BMI (Body Mass Index)", "BP (Blood Pressure)", "BPD (Bronchopulmonary Dysplasia)", "BUN (Blood Urea Nitrogen)", "CA (Cancer)", "CAD (Coronary Artery Disease)", "CBC (Complete Blood Count)", "CCU (Cardiac Care Unit)", "CHF (Congestive Heart Failure)", "COPD (Chronic Obstructive Pulmonary Disease)", "CPAP (Continuous Positive Airway Pressure)", "CPR (Cardiopulmonary Resuscitation)", "CSF (Cerebrospinal Fluid)", "CT (Computed Tomography)", "CVA (Cerebrovascular Accident)", "CXR (Chest X-Ray)", "D&C (Dilation and Curettage)", "DVT (Deep Vein Thrombosis)", "Dx (Diagnosis)", "ECG (Electrocardiogram)", "EEG (Electroencephalogram)", "EHR (Electronic Health Record)", "EMR (Electronic Medical Record)", "EPS (Electrophysiology Study)", "ER (Emergency Room)", "ESR (Erythrocyte Sedimentation Rate)", "ESRD (End Stage Renal Disease)", "FDA (Food and Drug Administration)", "GABA (Gamma-Aminobutyric Acid)", "GERD (Gastroesophageal Reflux Disease)", "GI (Gastrointestinal)", "GU (Genitourinary)", "H&P (History and Physical)", "HAV (Hepatitis A Virus)", "HBV (Hepatitis B Virus)", "HCV (Hepatitis C Virus)", "HIV (Human Immunodeficiency Virus)", "HR (Heart Rate)", "HSV (Herpes Simplex Virus)", "HTN (Hypertension)", "IBD (Inflammatory Bowel Disease)", "IBS (Irritable Bowel Syndrome)", "ICU (Intensive Care Unit)", "IM (Intramuscular)", "INR (International Normalized Ratio)", "IPPB (Intermittent Positive Pressure Breathing)", "IU (International Units)", "IV (Intravenous)", "IVP (Intravenous Pyelogram)", "KUB (Kidney, Ureter, Bladder)", "L&D (Labor and Delivery)", "LFT (Liver Function Test)", "LP (Lumbar Puncture)", "MD (Medical Doctor)", "MI (Myocardial Infarction)", "MRI (Magnetic Resonance Imaging)", "MRSA (Methicillin-resistant Staphylococcus aureus)", "MS (Multiple Sclerosis)", "NG (Nasogastric)", "NICU (Neonatal Intensive Care Unit)", "NPO (Nothing by mouth)", "NSAID (Nonsteroidal Anti-inflammatory Drug)", "O&P (Ova and Parasites)", "OB (Obstetrics)", "OCD (Obsessive-Compulsive Disorder)", "OD (Right eye)", "OR (Operating Room)", "OS (Left eye)", "OT (Occupational Therapy)", "OTC (Over-the-counter)", "OU (Both eyes)", "PCP (Primary Care Physician)", "PET (Positron Emission Tomography)", "PID (Pelvic Inflammatory Disease)", "PICC (Peripherally Inserted Central Catheter)", "PKU (Phenylketonuria)", "PMH (Past Medical History)", "PMS (Premenstrual Syndrome)", "PPD (Purified Protein Derivative)", "PR (Per rectum)", "PRN (As needed)", "PSA (Prostate-Specific Antigen)", "PT (Physical Therapy)", "PTH (Parathyroid Hormone)", "PTSD (Post-Traumatic Stress Disorder)", "PUD (Peptic Ulcer Disease)", "QID (Four times a day)", "RA (Rheumatoid Arthritis)", "RBC (Red Blood Cell)", "RDS (Respiratory Distress Syndrome)", "RF (Rheumatoid Factor)", "RICE (Rest, Ice, Compression, Elevation)", "RLQ (Right Lower Quadrant)", "RN (Registered Nurse)", "ROM (Range of Motion)", "ROS (Review of Systems)", "RR (Respiratory Rate)", "RSV (Respiratory Syncytial Virus)", "Rx (Prescription)", "SIDS (Sudden Infant Death Syndrome)", "SOB (Shortness of Breath)", "SPF (Sun Protection Factor)", "STD (Sexually Transmitted Disease)", "TIA (Transient Ischemic Attack)", "TID (Three times a day)", "TPR (Temperature, Pulse, Respiration)", "TSH (Thyroid Stimulating Hormone)", "TURP (Transurethral Resection of Prostate)", "UA (Urinalysis)", "URI (Upper Respiratory Infection)", "UTI (Urinary Tract Infection)", "VDRL (Venereal Disease Research Laboratory)", "WBC (White Blood Cell)", "WNL (Within Normal Limits)", "XRT (Radiation Therapy)"]
acronyms += [f"ACR{i} (Acronym {i})" for i in range(1, 500)]

abbreviations = ["AA (Alcoholics Anonymous)", "ABG (Arterial Blood Gas)", "AC (Before meals)", "ACLS (Advanced Cardiac Life Support)", "ADL (Activities of Daily Living)", "ADHD (Attention Deficit Hyperactivity Disorder)", "AF (Atrial Fibrillation)", "AHA (American Heart Association)", "AKA (Above Knee Amputation)", "ALS (Advanced Life Support)", "AMA (Against Medical Advice)", "AMI (Acute Myocardial Infarction)", "ANA (Antinuclear Antibody)", "AP (Anterior-Posterior)", "APAP (Acetaminophen)", "ARDS (Acute Respiratory Distress Syndrome)", "ARF (Acute Renal Failure)", "ASAP (As Soon As Possible)", "ASD (Atrial Septal Defect)", "AST (Aspartate Aminotransferase)", "AV (Atrioventricular)", "BBB (Bundle Branch Block)", "BC (Bone Conductivity)", "BCG (Bacille Calmette-Guérin)", "BKA (Below Knee Amputation)", "BLS (Basic Life Support)", "BM (Bowel Movement)", "BMD (Bone Mineral Density)", "BMR (Basal Metabolic Rate)", "BPH (Benign Prostatic Hyperplasia)", "BUN (Blood Urea Nitrogen)", "BX (Biopsy)", "C (Celsius)", "C&S (Culture and Sensitivity)", "CABG (Coronary Artery Bypass Graft)", "CAD (Coronary Artery Disease)", "CAP (Community-Acquired Pneumonia)", "CBC (Complete Blood Count)", "CBR (Complete Bed Rest)", "CC (Chief Complaint)", "CCU (Coronary Care Unit)", "CF (Cystic Fibrosis)", "CHF (Congestive Heart Failure)", "CKD (Chronic Kidney Disease)", "CNS (Central Nervous System)", "CO (Carbon Monoxide)", "COPD (Chronic Obstructive Pulmonary Disease)", "CP (Cerebral Palsy)", "CPK (Creatine Phosphokinase)", "CPR (Cardiopulmonary Resuscitation)", "CRF (Chronic Renal Failure)", "CSF (Cerebrospinal Fluid)", "CT (Computed Tomography)", "CVA (Cerebrovascular Accident)", "CVP (Central Venous Pressure)", "D&C (Dilation and Curettage)", "D5W (5% Dextrose in Water)", "DBP (Diastolic Blood Pressure)", "DIC (Disseminated Intravascular Coagulation)", "DJD (Degenerative Joint Disease)", "DM (Diabetes Mellitus)", "DNA (Deoxyribonucleic Acid)", "DOE (Dyspnea on Exertion)", "DPT (Diphtheria, Pertussis, Tetanus)", "DTR (Deep Tendon Reflex)", "DVT (Deep Vein Thrombosis)", "Dx (Diagnosis)", "ECG (Electrocardiogram)", "ECT (Electroconvulsive Therapy)", "ED (Emergency Department)", "EEG (Electroencephalogram)", "EENT (Eye, Ear, Nose, Throat)", "EKG (Electrocardiogram)", "EMG (Electromyogram)", "ERCP (Endoscopic Retrograde Cholangiopancreatography)", "ESR (Erythrocyte Sedimentation Rate)", "ETOH (Alcohol)", "FBS (Fasting Blood Sugar)", "FDA (Food and Drug Administration)", "FEV1 (Forced Expiratory Volume in 1 second)", "FHR (Fetal Heart Rate)", "FNA (Fine Needle Aspiration)", "FVC (Forced Vital Capacity)", "GB (Gallbladder)", "GFR (Glomerular Filtration Rate)", "GI (Gastrointestinal)", "GP (General Practitioner)", "GU (Genitourinary)", "H&P (History and Physical)", "HA (Headache)", "Hb (Hemoglobin)", "Hct (Hematocrit)", "HDL (High Density Lipoprotein)", "HIV (Human Immunodeficiency Virus)", "HR (Heart Rate)", "HRT (Hormone Replacement Therapy)", "HSV (Herpes Simplex Virus)", "HTN (Hypertension)", "ICP (Intracranial Pressure)", "ICU (Intensive Care Unit)", "ID (Intradermal)", "Ig (Immunoglobulin)", "IM (Intramuscular)", "INR (International Normalized Ratio)", "IP (Intraperitoneal)", "IT (Intrathecal)", "IU (International Units)", "IUD (Intrauterine Device)", "IV (Intravenous)", "IVP (Intravenous Push)", "K (Potassium)", "L&D (Labor and Delivery)", "LFT (Liver Function Test)", "LLQ (Left Lower Quadrant)", "LOC (Loss of Consciousness)", "LP (Lumbar Puncture)", "LUQ (Left Upper Quadrant)", "LV (Left Ventricle)", "MCH (Mean Corpuscular Hemoglobin)", "MCHC (Mean Corpuscular Hemoglobin Concentration)", "MCV (Mean Corpuscular Volume)", "MD (Medical Doctor)", "MI (Myocardial Infarction)", "MICU (Medical Intensive Care Unit)", "MMR (Measles, Mumps, Rubella)", "MRI (Magnetic Resonance Imaging)", "MRSA (Methicillin-resistant Staphylococcus aureus)", "MS (Multiple Sclerosis)", "MVA (Motor Vehicle Accident)", "Na (Sodium)", "NICU (Neonatal Intensive Care Unit)", "NKDA (No Known Drug Allergies)", "NPO (Nothing by mouth)", "NSAID (Nonsteroidal Anti-inflammatory Drug)", "NSR (Normal Sinus Rhythm)", "O&P (Ova and Parasites)", "OB (Obstetrics)", "OD (Right eye)", "OR (Operating Room)", "OS (Left eye)", "OT (Occupational Therapy)", "OTC (Over-the-counter)", "OU (Both eyes)", "P (Pulse)", "PALS (Pediatric Advanced Life Support)", "PCA (Patient Controlled Analgesia)", "PCP (Primary Care Physician)", "PDA (Patent Ductus Arteriosus)", "PE (Physical Examination)", "PEEP (Positive End-Expiratory Pressure)", "PET (Positron Emission Tomography)", "PICC (Peripherally Inserted Central Catheter)", "PID (Pelvic Inflammatory Disease)", "PICU (Pediatric Intensive Care Unit)", "PKU (Phenylketonuria)", "PMH (Past Medical History)", "PMS (Premenstrual Syndrome)", "PO (By mouth)", "PPD (Purified Protein Derivative)", "PR (Per rectum)", "PRN (As needed)", "PSA (Prostate-Specific Antigen)", "PT (Physical Therapy)", "PTH (Parathyroid Hormone)", "PTT (Partial Thromboplastin Time)", "PUD (Peptic Ulcer Disease)", "Q2h (Every 2 hours)", "QAM (Every morning)", "QHS (Every night)", "QID (Four times a day)", "QOD (Every other day)", "R (Respiration)", "RA (Rheumatoid Arthritis)", "RBC (Red Blood Cell)", "RDS (Respiratory Distress Syndrome)", "RF (Rheumatoid Factor)", "RICE (Rest, Ice, Compression, Elevation)", "RLQ (Right Lower Quadrant)", "RN (Registered Nurse)", "RNA (Ribonucleic Acid)", "ROM (Range of Motion)", "ROS (Review of Systems)", "RR (Respiratory Rate)", "RSV (Respiratory Syncytial Virus)", "RT (Respiratory Therapy)", "RUQ (Right Upper Quadrant)", "Rx (Prescription)", "S (Without)", "SIDS (Sudden Infant Death Syndrome)", "SLE (Systemic Lupus Erythematosus)", "SOB (Shortness of Breath)", "SPF (Sun Protection Factor)", "SSRI (Selective Serotonin Reuptake Inhibitor)", "STD (Sexually Transmitted Disease)", "SVT (Supraventricular Tachycardia)", "T (Temperature)", "T&A (Tonsillectomy and Adenoidectomy)", "TIA (Transient Ischemic Attack)", "TID (Three times a day)", "TKO (To Keep Open)", "TPN (Total Parenteral Nutrition)", "TPR (Temperature, Pulse, Respiration)", "TSH (Thyroid Stimulating Hormone)", "TURP (Transurethral Resection of Prostate)", "Tx (Treatment)", "UA (Urinalysis)", "UAC (Umbilical Artery Catheter)", "UGI (Upper Gastrointestinal)", "URI (Upper Respiratory Infection)", "UTI (Urinary Tract Infection)", "UVC (Umbilical Venous Catheter)", "VDRL (Venereal Disease Research Laboratory)", "VSD (Ventricular Septal Defect)", "WBC (White Blood Cell)", "WNL (Within Normal Limits)", "XRT (Radiation Therapy)"]
abbreviations += [f"ABBR{i} (Abbreviation {i})" for i in range(1, 500)]

def get_items(base_list, lesson_num, count=50):
    start = (lesson_num - 1) * count
    end = start + count
    if end <= len(base_list):
        return base_list[start:end]
    else:
        first_part = base_list[start:]
        remaining = count - len(first_part)
        second_part = base_list[:remaining]
        return first_part + second_part

# ========== AUDIO FUNCTION ==========
def play_audio(text, key):
    if not EDGE_TTS_AVAILABLE:
        st.info("🔇 Audio disabled. Please install edge-tts.")
        return
    if st.button(f"🔊", key=key):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            try:
                generate_audio(text, tmp.name, VOICE)
                with open(tmp.name, "rb") as f:
                    audio_bytes = f.read()
                    b64 = base64.b64encode(audio_bytes).decode()
                    st.markdown(f'<audio controls src="data:audio/mp3;base64,{b64}" autoplay style="width: 100%;"></audio>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Audio error: {e}")
            finally:
                if os.path.exists(tmp.name):
                    os.unlink(tmp.name)

# ========== DISPLAY LESSON ==========
st.markdown(f"## 📖 Lesson {lesson_number}")

terms = get_items(medical_terms, lesson_number, 50)
acros = get_items(acronyms, lesson_number, 50)
abbrs = get_items(abbreviations, lesson_number, 50)

tab1, tab2, tab3 = st.tabs(["📚 Medical Terminology", "🔤 Acronyms", "✍️ Abbreviations"])

# ----- TAB 1: Medical Terms with explanation and audio -----
with tab1:
    st.subheader("🏥 Medical Terms (50)")
    for idx, term in enumerate(terms):
        st.markdown(f"**{idx+1}. {term}**")
        col1, col2 = st.columns([1, 4])
        with col1:
            play_audio(term, f"term_{lesson_number}_{idx}")
        with col2:
            explanation = get_term_explanation(term)
            st.caption(f"📖 {explanation}")
            play_audio(explanation, f"term_expl_{lesson_number}_{idx}")
        st.markdown("---")

# ----- TAB 2: Acronyms with explanation and audio -----
with tab2:
    st.subheader("🔤 Acronyms (50)")
    for idx, acro in enumerate(acros):
        st.markdown(f"**{idx+1}. {acro}**")
        col1, col2 = st.columns([1, 4])
        with col1:
            play_audio(acro, f"acro_{lesson_number}_{idx}")
        with col2:
            explanation = get_acronym_explanation(acro)
            st.caption(f"📖 {explanation}")
            play_audio(explanation, f"acro_expl_{lesson_number}_{idx}")
        st.markdown("---")

# ----- TAB 3: Abbreviations with explanation and audio -----
with tab3:
    st.subheader("✍️ Abbreviations (50)")
    for idx, abbr in enumerate(abbrs):
        st.markdown(f"**{idx+1}. {abbr}**")
        col1, col2 = st.columns([1, 4])
        with col1:
            play_audio(abbr, f"abbr_{lesson_number}_{idx}")
        with col2:
            explanation = get_abbreviation_explanation(abbr)
            st.caption(f"📖 {explanation}")
            play_audio(explanation, f"abbr_expl_{lesson_number}_{idx}")
        st.markdown("---")

# ----- Milestone on lesson 20 -----
if lesson_number == 20:
    st.markdown("---")
    st.markdown("## 🎓 Congratulations! You have completed Book 2 of Medical Vocabulary.")
    st.markdown("""
    ### 📞 To continue with advanced medical interpreting courses, contact us:
    - **Gesner Deslandes** – Founder
    - 📱 WhatsApp: (509) 4738-5663
    - 📧 Email: deslandes78@gmail.com
    - 🌐 [Main website](https://globalinternetsitepy-abh7v6tnmskxxnuplrdcgk.streamlit.app/)
    
    Keep practicing and building your medical vocabulary!
    """)
