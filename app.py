import streamlit as st
import pandas as pd
import json
import re
from io import BytesIO
from gtts import gTTS
from urllib.parse import quote_plus

try:
    from google.genai import types
except ImportError:
    types = None

from database import (
    init_db, save_scan, get_history, delete_scan,
    clear_history, save_health_profile, get_health_profile
)

from auth import register_user, login_user

# Password reset functions from auth.py
try:
    from auth import (
        create_password_reset,
        verify_reset_otp,
        reset_password
    )
    RESET_AVAILABLE = True
except ImportError:
    RESET_AVAILABLE = False

from modules.label_scanner import extract_text, analyze_ingredients
from modules.health import health_recommendations
from modules.alternatives import get_alternatives
from modules.assistant import food_assistant
from modules.voice_assistant import get_gemini_client, get_gemini_model

try:
    from modules.voice_assistant import translate_texts
except ImportError:
    def translate_texts(items, target_language="Telugu"):
        return items


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="NutriGuard AI",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# BRAND LOGO - KEEPING YOUR ORIGINAL LOGO
# ============================================================

def show_brand_mark(size=55):
    st.markdown(
        f"""
        <div style="
            width:{size}px;
            height:{size}px;
            display:flex;
            align-items:center;
            justify-content:center;">
            <svg width="{size}" height="{size}" viewBox="0 0 100 100">
                <rect x="3" y="3" width="94" height="94"
                      rx="27" fill="#398568"/>
                <path d="M50 13 L80 25 V49
                         C80 68 67 83 50 90
                         C33 83 20 68 20 49 V25 Z"
                      fill="none"
                      stroke="#FFFFFF"
                      stroke-width="4"/>
                <path d="M31 58
                         C34 39 49 29 69 31
                         C67 52 54 68 36 67 Z"
                      fill="#B8DEC5"/>
                <path d="M34 70
                         C43 55 54 45 67 37"
                      fill="none"
                      stroke="#FFFFFF"
                      stroke-width="3.5"
                      stroke-linecap="round"/>
            </svg>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# GLOBAL CSS - BRIGHTER PREMIUM GREEN THEME
# ============================================================

st.markdown("""
<style>

:root {
    --green: #398568;
    --dark: #263F36;
    --mint: #E8F3EC;
    --cream: #FFFFFF;
    --text: #30443A;
    --muted: #718078;
    --border: #E5EAE5;
}

.stApp,
[data-testid="stAppViewContainer"] {
    background: #F5FAF6;
    color: #30443A;
}

[data-testid="stHeader"] {
    background: rgba(245,250,246,0.96);
}

.block-container {
    max-width: 1320px !important;
    padding: 1.5rem 2rem 3rem !important;
}

h1, h2, h3, h4, h5 {
    color: #263F36 !important;
}

p, label {
    color: #52645A;
}

[data-testid="stMarkdownContainer"] p {
    color: #52645A;
}

[data-testid="stSidebar"] {
    background: #EDF6EF;
    border-right: 1px solid #DDE9DF;
}

[data-testid="stSidebar"] * {
    color: #30443A !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: #FFFFFF;
    border: 1px solid #E1E9E1;
    border-radius: 9px;
    padding: 9px 12px;
    margin: 4px 0;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #E1F0E6;
    border-color: #70A98A;
}

div.stButton > button,
div.stFormSubmitButton > button,
[data-testid="stLinkButton"] a {
    background: #398568 !important;
    color: #FFFFFF !important;
    border: 1px solid #398568 !important;
    border-radius: 9px !important;
    min-height: 42px !important;
    font-weight: 600 !important;
}

div.stButton > button p,
div.stFormSubmitButton > button p {
    color: #FFFFFF !important;
}

div.stButton > button:hover {
    background: #2D7056 !important;
    border-color: #2D7056 !important;
}

input, textarea {
    background: #FFFFFF !important;
    color: #263F36 !important;
    border-radius: 8px !important;
}

[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    color: #263F36 !important;
}

[data-testid="stFileUploader"] section {
    background: #F4F9F5;
    border: 1px dashed #8CB69B;
    border-radius: 12px;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E5EAE5;
}

[data-testid="stMetric"] label {
    color: #718078 !important;
}

[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #263F36 !important;
}

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E5EAE5;
    border-radius: 10px;
}

hr {
    border-color: #E1EAE2;
}

/* Hero */

.hero-box {
    background: linear-gradient(135deg, #F0F8F1, #E3F2E7);
    border: 1px solid #D9EBDD;
    border-radius: 20px;
    padding: 38px;
    min-height: 345px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.hero-tag {
    color: #398568;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

.hero-title {
    color: #263F36 !important;
    font-size: clamp(30px, 3.4vw, 45px);
    line-height: 1.2;
    font-weight: 800;
    margin: 17px 0;
}

.hero-description {
    color: #586B60;
    font-size: 16px;
    line-height: 1.8;
}

/* Hero collage */

.hero-collage {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    grid-template-rows: 150px 150px;
    gap: 9px;
    padding: 10px;
    background: #FFFFFF;
    border: 1px solid #E3ECE4;
    border-radius: 18px;
    box-shadow: 0 5px 20px rgba(30,60,40,0.06);
}

.hero-collage img {
    width: 100%;
    height: 150px;
    object-fit: contain;
    background: #FFFFFF;
    border-radius: 10px;
    padding: 5px;
}

/* Section headings */

.section-title {
    color: #263F36;
    font-size: 28px;
    font-weight: 800;
    margin-top: 25px;
    margin-bottom: 8px;
}

.section-description {
    color: #718078;
    margin-bottom: 22px;
}

/* Product cards */

.food-category-card {
    background: #FFFFFF;
    border: 1px solid #E5EAE5;
    border-radius: 15px;
    padding: 12px;
    height: 100%;
    min-height: 315px;
    box-shadow: 0 4px 15px rgba(30,60,40,0.05);
}

.food-category-image {
    width: 100%;
    height: 205px;
    object-fit: contain;
    background: #FFFFFF;
    border: 1px solid #F0F2EF;
    border-radius: 10px;
    padding: 8px;
}

.food-category-card h3 {
    color: #263F36;
    font-size: 18px;
    margin-top: 12px;
    min-height: 28px;
}

.food-category-card p {
    color: #718078;
    font-size: 13px;
    line-height: 1.6;
}

/* Feature cards */

.feature-card {
    background: #FFFFFF;
    border: 1px solid #E5EAE5;
    border-radius: 14px;
    padding: 22px;
    min-height: 175px;
    margin-bottom: 16px;
    box-shadow: 0 4px 14px rgba(30,60,40,0.04);
}

.feature-card h3 {
    color: #263F36;
    font-size: 18px;
}

.feature-card p {
    color: #718078;
    font-size: 14px;
    line-height: 1.6;
}

/* Steps */

.step-card {
    background: #F0F7F1;
    border: 1px solid #E1EAE1;
    border-radius: 13px;
    padding: 19px;
    min-height: 160px;
}

.step-number {
    color: #398568;
    font-size: 25px;
    font-weight: 800;
}

/* Auth card */

.auth-card {
    background: #FFFFFF;
    border: 1px solid #E1EAE1;
    border-radius: 16px;
    padding: 25px;
    box-shadow: 0 5px 22px rgba(30,60,40,0.06);
}

/* Footer */

.footer-box {
    background: #EDF6EF;
    border: 1px solid #E1EAE1;
    color: #263F36;
    padding: 28px;
    border-radius: 16px;
    text-align: center;
    margin-top: 35px;
}

.footer-box p {
    color: #718078;
}

@media(max-width: 768px) {
    .block-container {
        padding: .7rem .8rem 2rem !important;
    }

    .hero-box {
        padding: 24px;
        min-height: auto;
    }

    .hero-title {
        font-size: 29px;
    }

    .hero-collage {
        grid-template-rows: 100px 100px;
    }

    .hero-collage img {
        height: 100px;
    }

    .food-category-image {
        height: 165px;
    }
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# DATABASE
# ============================================================

init_db()


# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "user": None,
    "page": "Dashboard",
    "language": "English",
    "last_analysis": None,
    "last_bmi": None,
    "last_ocr_text": "",
    "auth_mode": "Home",
    "confirm_clear": False,
    "reset_email": "",
    "reset_stage": "email",
    "otp_verified": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

LANG = st.session_state.language == "తెలుగు"


# ============================================================
# TRANSLATIONS
# ============================================================

UI = {
    "English": {
        "welcome": "Your AI Food Safety & Nutrition Assistant",
        "login": "Sign In",
        "register": "Sign Up",
        "name": "Full name",
        "email": "Email address",
        "password": "Password",
        "confirm": "Confirm password",
        "complete": "Please complete all fields.",
        "valid_email": "Enter a valid email address.",
        "password_length": "Password must contain at least 8 characters.",
        "password_match": "Passwords do not match.",
        "logout": "Logout",
        "navigation": "Navigation",
        "dashboard": "Dashboard",
        "scanner": "Food Label Scanner",
        "health": "My Health Profile",
        "alerts": "Allergen & Ingredient Alerts",
        "alternatives": "Food Alternatives",
        "assistant": "AI Food Assistant",
        "care": "Allergy Care",
        "insights": "BMI Calculator",
        "history": "Analysis History",
        "about": "About",
        "language": "Language / భాష",
        "dashboard_text": "Scan food labels, understand ingredients, identify potential allergens and explore food choices.",
        "upload": "Upload a food label image",
        "uploaded": "Uploaded food label",
        "analyze": "Analyze Food Label",
        "no_text": "No readable text found. Please try a clearer image.",
        "extracted": "Text detected from the label",
        "allergen_alerts": "Your allergy alerts",
        "no_personal": "No saved personal allergens were detected in the scanned text.",
        "other_allergens": "Other detected allergens",
        "none": "None detected in the extracted text.",
        "warnings": "Ingredient warnings",
        "no_warnings": "No listed warning ingredients were detected.",
        "recommendations": "Food-related recommendations",
        "saved": "Scan analysis saved to your history.",
        "scan_error": "Unable to analyze this image",
        "conditions": "Health conditions (optional)",
        "allergies": "Food allergies (comma-separated)",
        "preferences": "Food preferences (e.g. vegetarian, vegan)",
        "consent": "I agree to save this information for personalized food recommendations.",
        "save_profile": "Save Health Profile",
        "profile_saved": "Health profile saved.",
        "consent_needed": "Please provide consent before saving this information.",
        "saved_allergies": "Your saved food allergies",
        "no_allergies": "No food allergies saved.",
        "allergy_note": "Always check the full ingredient list and allergen declaration. OCR can miss small, blurred or unclear text.",
        "food_input": "Enter a food or product name",
        "find_alts": "Find food alternatives",
        "suggestions": "Suggested alternatives",
        "ask_question": "Type your food-related question",
        "ask": "Ask",
        "assistant_error": "The AI assistant could not answer right now.",
        "voice_title": "Ask by Voice",
        "voice_help": "Record your question about the scanned food label.",
        "record": "Record a voice question",
        "voice_empty": "Record a question first.",
        "voice_answer": "Voice question and answer",
        "voice_error": "Unable to process the voice recording",
        "emergency": "If you have difficulty breathing, swelling of the throat or tongue, faintness, or rapidly worsening symptoms, seek emergency medical help immediately. In India, call 112. If you have a prescribed epinephrine auto-injector, use it as directed. Do not delay emergency care to search for a clinic.",
        "first_aid": "General safety guidance",
        "stop_food": "Stop eating the suspected food.",
        "mild": "For a mild skin reaction, avoid scratching and seek medical advice.",
        "worsen": "Watch for worsening symptoms.",
        "remedies": "Do not rely on home remedies for a serious allergic reaction.",
        "plan": "Follow your clinician's allergy action plan.",
        "medical_help": "Find medical help",
        "city": "Enter a city or PIN code",
        "map_note": "Use a trusted map or healthcare directory. Confirm availability and emergency services directly.",
        "hospital_search": "Search hospitals",
        "bmi_height": "Height (cm)",
        "bmi_weight": "Weight (kg)",
        "bmi_calculate": "Calculate BMI",
        "bmi_value": "Your BMI",
        "bmi_category": "BMI Category",
        "bmi_underweight": "Underweight",
        "bmi_normal": "Normal weight",
        "bmi_overweight": "Overweight",
        "bmi_obesity": "Obesity",
        "bmi_note": "BMI is a screening measure, not a diagnosis. These standard adult categories are not intended for children, teenagers, or pregnant people. A healthcare professional can interpret your result in context.",
        "bmi_invalid": "Please enter valid height and weight values.",
        "successful": "Successful food scans",
        "insight_note": "Insights become more useful as you scan products with readable labels.",
        "recent": "Recently scanned products",
        "no_history": "No successful scans saved yet.",
        "delete": "Delete",
        "clear": "Clear all scan history",
        "confirm_clear": "Are you sure you want to clear all scan history?",
        "yes_clear": "Yes, clear all",
        "cancel": "Cancel",
        "about_intro": "NutriGuard AI helps users read food labels, understand ingredients, identify possible allergens and make informed food choices.",
        "features": "Features",
        "analysis_saved": "Analysis saved.",
        "logged_out": "You have been logged out.",
        "scanner_help": "Upload a clear photo of the packaged food label. Ensure the ingredients and nutrition facts table are readable.",
        "scan_done": "Food packet scan completed.",
        "gemini_structured": "Gemini AI organized the details extracted by OCR. Values that are not clearly visible on the package are reported as not identified.",
        "gemini_fallback": "Gemini could not structure the label details. OCR details and ingredient checks are shown instead. Check the API key and model settings.",
        "safety_check": "Allergen & Ingredient Safety Check",
        "other_detected": "Other detected allergens",
        "ingredient_warnings": "Ingredient warnings",
        "ocr_original": "View the original text extracted by OCR",
        "answer": "Answer",
        "send_voice": "Send voice question to Gemini",
        "voice_unclear": "Gemini could not answer. Please record the question again clearly.",
        "voice_help_note": "Check that your Gemini API key is valid, the selected model accepts audio, and the recording is clear.",
        "about_intro": "NutriGuard AI helps you understand ingredients, nutrition information, and potential allergens in food labels.",
        "footer": "© 2026 NutriGuard AI | Smart Food Label Intelligence",
        "forgot": "Forgot Password?",
        "send_otp": "Send OTP",
        "verify_otp": "Verify OTP",
        "otp": "Enter 6-digit OTP",
        "new_password": "New password",
        "reset_password": "Reset Password",
        "back_signin": "Back to Sign In",
        "otp_sent": "If the account exists, an OTP has been sent to your email.",
        "password_reset": "Password reset successful. Please sign in.",
        "reset_unavailable": "Password reset is not configured. Check auth.py."
    },

    "తెలుగు": {
        "welcome": "మీ AI ఆహార భద్రత మరియు పోషకాహార సహాయకుడు",
        "login": "లాగిన్",
        "register": "సైన్ అప్",
        "name": "పూర్తి పేరు",
        "email": "ఈమెయిల్ చిరునామా",
        "password": "పాస్‌వర్డ్",
        "confirm": "పాస్‌వర్డ్‌ను నిర్ధారించండి",
        "complete": "దయచేసి అన్ని వివరాలు నమోదు చేయండి.",
        "valid_email": "సరైన ఈమెయిల్ చిరునామా నమోదు చేయండి.",
        "password_length": "పాస్‌వర్డ్ కనీసం 8 అక్షరాలు ఉండాలి.",
        "password_match": "రెండు పాస్‌వర్డ్‌లు సరిపోలడం లేదు.",
        "logout": "లాగ్అవుట్",
        "navigation": "మెనూ",
        "dashboard": "డాష్‌బోర్డ్",
        "scanner": "ఆహార లేబుల్ స్కానర్",
        "health": "నా ఆరోగ్య వివరాలు",
        "alerts": "అలర్జీ మరియు పదార్థాల హెచ్చరికలు",
        "alternatives": "ఆహార ప్రత్యామ్నాయాలు",
        "assistant": "AI ఆహార సహాయకుడు",
        "care": "అలర్జీ సంరక్షణ",
        "insights": "BMI కాలిక్యులేటర్",
        "history": "విశ్లేషణ చరిత్ర",
        "about": "మా గురించి",
        "language": "భాష / Language",
        "dashboard_text": "ఆహార లేబుళ్లను స్కాన్ చేసి, పదార్థాలను అర్థం చేసుకొని, అలర్జీ కలిగించే పదార్థాలను గుర్తించండి.",
        "upload": "ఆహార లేబుల్ చిత్రాన్ని అప్‌లోడ్ చేయండి",
        "uploaded": "అప్‌లోడ్ చేసిన ఆహార లేబుల్",
        "analyze": "ఆహార లేబుల్‌ను విశ్లేషించండి",
        "no_text": "చదవగలిగే సమాచారం కనిపించలేదు. స్పష్టమైన చిత్రాన్ని ప్రయత్నించండి.",
        "extracted": "లేబుల్‌లో గుర్తించిన సమాచారం",
        "allergen_alerts": "మీ అలర్జీ హెచ్చరికలు",
        "no_personal": "మీ ఆరోగ్య ప్రొఫైల్‌లోని అలర్జీలు గుర్తించబడలేదు.",
        "other_allergens": "ఇతర గుర్తించిన అలర్జీ పదార్థాలు",
        "none": "ఏవీ గుర్తించబడలేదు.",
        "warnings": "హెచ్చరిక కలిగించే పదార్థాలు",
        "no_warnings": "హెచ్చరిక పదార్థాలు గుర్తించబడలేదు.",
        "recommendations": "ఆహారానికి సంబంధించిన సూచనలు",
        "saved": "స్కాన్ విశ్లేషణ చరిత్రలో భద్రపరచబడింది.",
        "scan_error": "ఈ చిత్రాన్ని విశ్లేషించలేకపోయాము",
        "conditions": "ఆరోగ్య సమస్యలు (ఐచ్ఛికం)",
        "allergies": "ఆహార అలర్జీలు (కామాతో వేరు చేయండి)",
        "preferences": "ఆహార అభిరుచులు (ఉదా: శాకాహారం, వీగన్)",
        "consent": "వ్యక్తిగత ఆహార సూచనల కోసం ఈ సమాచారాన్ని భద్రపరచడానికి నేను అంగీకరిస్తున్నాను.",
        "save_profile": "ఆరోగ్య వివరాలను భద్రపరచండి",
        "profile_saved": "ఆరోగ్య వివరాలు భద్రపరచబడ్డాయి.",
        "consent_needed": "ఈ సమాచారాన్ని భద్రపరచడానికి మీ అనుమతి అవసరం.",
        "saved_allergies": "మీరు భద్రపరచిన ఆహార అలర్జీలు",
        "no_allergies": "ఆహార అలర్జీలు నమోదు చేయలేదు.",
        "allergy_note": "ప్రతి ఉత్పత్తి పూర్తి పదార్థాల జాబితా మరియు అలర్జీ ప్రకటనను పరిశీలించండి. OCR చిన్న అక్షరాలను గుర్తించకపోవచ్చు.",
        "food_input": "ఆహారం లేదా ఉత్పత్తి పేరు నమోదు చేయండి",
        "find_alts": "ఆహార ప్రత్యామ్నాయాలను కనుగొనండి",
        "suggestions": "సూచించిన ప్రత్యామ్నాయాలు",
        "ask_question": "ఆహారానికి సంబంధించిన మీ ప్రశ్నను నమోదు చేయండి",
        "ask": "ప్రశ్న అడగండి",
        "assistant_error": "ప్రస్తుతం AI సహాయకుడు సమాధానం ఇవ్వలేకపోయాడు.",
        "voice_title": "వాయిస్ ద్వారా ప్రశ్న అడగండి",
        "voice_help": "స్కాన్ చేసిన ఆహార లేబుల్ గురించి మీ ప్రశ్నను రికార్డ్ చేయండి.",
        "record": "వాయిస్ ప్రశ్నను రికార్డ్ చేయండి",
        "voice_empty": "ముందుగా మీ ప్రశ్నను రికార్డ్ చేయండి.",
        "voice_answer": "వాయిస్ ప్రశ్న మరియు సమాధానం",
        "voice_error": "వాయిస్ రికార్డింగ్‌ను ప్రాసెస్ చేయలేకపోయాము",
        "emergency": "శ్వాస తీసుకోవడంలో ఇబ్బంది, గొంతు లేదా నాలుక వాపు, స్పృహ తప్పినట్లు అనిపించడం లేదా లక్షణాలు వేగంగా పెరగడం ఉంటే వెంటనే అత్యవసర వైద్య సహాయం పొందండి. భారతదేశంలో 112కు కాల్ చేయండి.",
        "first_aid": "సాధారణ భద్రతా సూచనలు",
        "stop_food": "అనుమానం ఉన్న ఆహారాన్ని తినడం ఆపండి.",
        "mild": "తేలికపాటి చర్మ ప్రతిచర్య ఉంటే గోకకుండా వైద్య సలహా తీసుకోండి.",
        "worsen": "లక్షణాలు పెరుగుతున్నాయేమో గమనించండి.",
        "remedies": "తీవ్రమైన అలర్జీకి ఇంటి చిట్కాలపై ఆధారపడవద్దు.",
        "plan": "మీ వైద్యుడు ఇచ్చిన అలర్జీ కార్యాచరణ ప్రణాళికను అనుసరించండి.",
        "medical_help": "వైద్య సహాయం కనుగొనండి",
        "city": "నగరం లేదా పిన్ కోడ్ నమోదు చేయండి",
        "map_note": "నమ్మకమైన మ్యాప్ లేదా ఆరోగ్య సేవల డైరెక్టరీని ఉపయోగించండి.",
        "hospital_search": "ఆసుపత్రుల కోసం వెతకండి",
        "bmi_height": "ఎత్తు (సెం.మీ.)",
        "bmi_weight": "బరువు (కిలోలు)",
        "bmi_calculate": "BMI లెక్కించండి",
        "bmi_value": "మీ BMI",
        "bmi_category": "BMI వర్గం",
        "bmi_underweight": "తక్కువ బరువు",
        "bmi_normal": "సాధారణ బరువు",
        "bmi_overweight": "అధిక బరువు",
        "bmi_obesity": "ఊబకాయం",
        "bmi_note": "BMI అనేది ప్రాథమిక స్క్రీనింగ్ కొలత మాత్రమే; వ్యాధి నిర్ధారణ కాదు. ఈ సాధారణ పెద్దల వర్గీకరణ పిల్లలు, టీనేజర్లు లేదా గర్భిణీలకు వర్తించదు. మీ పరిస్థితికి అనుగుణంగా ఫలితాన్ని వైద్య నిపుణుడు అర్థం చేసుకోవాలి.",
        "bmi_invalid": "దయచేసి సరైన ఎత్తు మరియు బరువు నమోదు చేయండి.",
        "successful": "విజయవంతమైన ఆహార స్కాన్‌లు",
        "insight_note": "స్పష్టమైన లేబుళ్లను ఎక్కువగా స్కాన్ చేసినప్పుడు సమాచారం మరింత ఉపయోగకరంగా ఉంటుంది.",
        "recent": "ఇటీవల స్కాన్ చేసిన ఉత్పత్తులు",
        "no_history": "ఇంకా విజయవంతమైన స్కాన్‌లు భద్రపరచలేదు.",
        "delete": "తొలగించండి",
        "clear": "స్కాన్ చరిత్ర మొత్తం తొలగించండి",
        "confirm_clear": "స్కాన్ చరిత్ర మొత్తాన్ని తొలగించాలనుకుంటున్నారా?",
        "yes_clear": "అవును, మొత్తం తొలగించండి",
        "cancel": "రద్దు చేయండి",
        "about_intro": "NutriGuard AI ఆహార లేబుళ్లను చదవడానికి, పదార్థాలను అర్థం చేసుకోవడానికి, అలర్జీ అవకాశాలను గుర్తించడానికి సహాయపడుతుంది.",
        "features": "ప్రధాన ఫీచర్లు",
        "analysis_saved": "విశ్లేషణ భద్రపరచబడింది.",
        "logged_out": "మీరు లాగ్అవుట్ అయ్యారు.",
        "scanner_help": "ప్యాకేజ్డ్ ఫుడ్ ప్యాకెట్ ఫోటోను స్పష్టంగా అప్‌లోడ్ చేయండి. పదార్థాలు మరియు పోషక విలువల పట్టిక చదవగలిగేలా ఉండాలి.",
        "scan_done": "ఆహార ప్యాకెట్ స్కాన్ పూర్తయింది.",
        "gemini_structured": "OCR ద్వారా పొందిన వివరాలను Gemini AI క్రమబద్ధీకరించింది. ప్యాకెట్‌పై స్పష్టంగా కనిపించని విలువలను గుర్తించలేదని చూపిస్తుంది.",
        "gemini_fallback": "Gemini వివరాలను క్రమబద్ధీకరించలేకపోయింది. OCR వివరాలు చూపించబడుతున్నాయి.",
        "safety_check": "అలర్జీ మరియు పదార్థాల భద్రతా తనిఖీ",
        "other_detected": "ఇతర గుర్తించిన అలర్జీ పదార్థాలు",
        "ingredient_warnings": "పదార్థాల హెచ్చరికలు",
        "ocr_original": "OCR ద్వారా పొందిన అసలు టెక్స్ట్‌ను చూడండి",
        "answer": "సమాధానం",
        "send_voice": "వాయిస్ ప్రశ్నను Geminiకి పంపండి",
        "voice_unclear": "Gemini సమాధానం ఇవ్వలేకపోయింది. మళ్లీ స్పష్టంగా రికార్డ్ చేయండి.",
        "voice_help_note": "Gemini API key మరియు model audio support‌ను పరిశీలించండి.",
        "about_intro": "NutriGuard AI ఆహార లేబుళ్లలోని పదార్థాలు, పోషక సమాచారం మరియు అలర్జీ అవకాశాలను అర్థం చేసుకోవడానికి సహాయపడుతుంది.",
        "footer": "© 2026 NutriGuard AI | స్మార్ట్ ఫుడ్ లేబుల్ ఇంటెలిజెన్స్",
        "forgot": "పాస్‌వర్డ్ మర్చిపోయారా?",
        "send_otp": "OTP పంపండి",
        "verify_otp": "OTP నిర్ధారించండి",
        "otp": "6 అంకెల OTP నమోదు చేయండి",
        "new_password": "కొత్త పాస్‌వర్డ్",
        "reset_password": "పాస్‌వర్డ్ మార్చండి",
        "back_signin": "లాగిన్‌కు తిరిగి వెళ్లండి",
        "otp_sent": "మీ ఖాతా ఉంటే OTP మీ ఈమెయిల్‌కు పంపబడుతుంది.",
        "password_reset": "పాస్‌వర్డ్ విజయవంతంగా మార్చబడింది. ఇప్పుడు లాగిన్ అవ్వండి.",
        "reset_unavailable": "Password reset కోసం auth.py సెటప్‌ను పరిశీలించండి."
    }
}


def t(key):
    return UI[st.session_state.language].get(key, key)


def translate_dynamic(items):
    if not items:
        return []

    if not LANG:
        return items

    try:
        return translate_texts(items, "Telugu")
    except Exception:
        return items


# ============================================================
# LANDING PAGE TEXT
# ============================================================

LANDING = {
    "English": {
        "tag": "SMARTER FOOD DECISIONS START HERE",
        "signin": "Sign In",
        "signup": "Sign Up",
        "back": "← Back to Home",
        "account": "NutriGuard AI Account",
        "account_hint": "Sign in to continue or create a new account.",
        "create": "Create your account",
        "welcome_back": "Welcome back",
        "create_account": "Create Account",
        "invalid_login": "Invalid email or password.",
        "hero_title": "Know What's Inside Your Food.",
        "hero_desc": "Understand packaged food labels with AI. Explore ingredients, nutrition facts, possible allergens and food claims before making your choice.",
        "get_started": "Get Started →",
        "hero_caption": "Packaged food categories",
        "explore": "Explore Packaged Foods",
        "explore_desc": "Explore different packaged food categories and understand the information printed on their labels.",
        "categories": [
            ("Chips Packets", "Explore packaged potato chips.", "🥔"),
            ("Biscuits & Cookies", "Explore biscuit and cookie packets.", "🍪"),
            ("Breakfast Cereals", "Explore packaged breakfast cereals.", "🥣"),
            ("Instant Noodles", "Explore instant noodle packets.", "🍜"),
            ("Chocolates", "Explore packaged chocolate bars.", "🍫"),
            ("Packaged Drinks", "Explore packaged drinks and bottles.", "🧃")
        ],
        "offers": "What NutriGuard AI Offers",
        "offers_desc": "Useful insights from the information available on packaged food labels.",
        "features": [
            ("📷", "Food Label Scanner", "Upload a food packet image and extract its printed label information."),
            ("📊", "Nutrition Information", "Understand calories, sugar, fat, protein and other available values."),
            ("⚠️", "Allergen Detection", "Identify possible allergens and compare them with your saved allergies."),
            ("🔍", "Ingredient Analysis", "Explore ingredients and understand possible warnings."),
            ("🛡️", "Food Claims Review", "Review product claims using information available on the label."),
            ("🤖", "AI Food Assistant", "Ask questions about food labels, ingredients and nutrition.")
        ],
        "how": "How It Works",
        "how_desc": "Four simple steps to understand your packaged food.",
        "steps": [
            ("01", "Upload", "Upload a clear image of your food packet label."),
            ("02", "Extract", "Extract printed text using OCR technology."),
            ("03", "Analyze", "Check ingredients and possible allergen warnings."),
            ("04", "Understand", "Review the available information and make informed choices.")
        ],
        "brandline": "Smart Food Label Intelligence",
        "branddesc": "Understand ingredients. Explore nutrition. Make informed choices.",
        "disclaimer": "Disclaimer: This educational tool may make mistakes when reading labels. Always verify details on the original packaging. It does not provide medical advice."
    },

    "తెలుగు": {
        "tag": "ఆహారం గురించి తెలుసుకొని మంచి నిర్ణయాలు తీసుకోండి",
        "signin": "లాగిన్",
        "signup": "సైన్ అప్",
        "back": "← హోమ్‌కు తిరిగి వెళ్లండి",
        "account": "NutriGuard AI ఖాతా",
        "account_hint": "కొనసాగడానికి లాగిన్ అవ్వండి లేదా కొత్త ఖాతాను సృష్టించండి.",
        "create": "మీ ఖాతాను సృష్టించండి",
        "welcome_back": "తిరిగి స్వాగతం",
        "create_account": "ఖాతాను సృష్టించండి",
        "invalid_login": "ఈ ఇమెయిల్ లేదా పాస్‌వర్డ్ సరైనది కాదు.",
        "hero_title": "మీరు తినే ఆహారంలో ఏముందో తెలుసుకోండి.",
        "hero_desc": "AI సహాయంతో ప్యాకేజ్డ్ ఫుడ్ లేబుళ్లను అర్థం చేసుకోండి. పదార్థాలు, పోషక విలువలు మరియు అలర్జీ సూచనలను పరిశీలించండి.",
        "get_started": "ప్రారంభించండి →",
        "hero_caption": "ప్యాకేజ్డ్ ఫుడ్ కేటగిరీలు",
        "explore": "ప్యాకేజ్డ్ ఫుడ్స్‌ను పరిశీలించండి",
        "explore_desc": "వివిధ ప్యాకేజ్డ్ ఫుడ్ కేటగిరీలను పరిశీలించి వాటి లేబుళ్ల వివరాలను అర్థం చేసుకోండి.",
        "categories": [
            ("చిప్స్ ప్యాకెట్లు", "ప్యాకేజ్డ్ చిప్స్ ఉత్పత్తులను పరిశీలించండి.", "🥔"),
            ("బిస్కెట్లు & కుకీస్", "బిస్కెట్ మరియు కుకీ ప్యాకెట్లను పరిశీలించండి.", "🍪"),
            ("బ్రేక్‌ఫాస్ట్ సీరియల్స్", "ప్యాకేజ్డ్ బ్రేక్‌ఫాస్ట్ సీరియల్స్‌ను పరిశీలించండి.", "🥣"),
            ("ఇన్‌స్టంట్ నూడుల్స్", "ఇన్‌స్టంట్ నూడుల్స్ ప్యాకెట్లను పరిశీలించండి.", "🍜"),
            ("చాక్లెట్లు", "ప్యాకేజ్డ్ చాక్లెట్ బార్లను పరిశీలించండి.", "🍫"),
            ("ప్యాకేజ్డ్ డ్రింక్స్", "ప్యాకేజ్డ్ డ్రింక్స్ మరియు బాటిళ్లను పరిశీలించండి.", "🧃")
        ],
        "offers": "NutriGuard AI అందించే సదుపాయాలు",
        "offers_desc": "ప్యాకేజ్డ్ ఫుడ్ లేబుళ్లలో ఉన్న సమాచారాన్ని సులభంగా అర్థం చేసుకోండి.",
        "features": [
            ("📷", "ఫుడ్ లేబుల్ స్కానర్", "ఆహార ప్యాకెట్ ఫోటో అప్‌లోడ్ చేసి వివరాలను పొందండి."),
            ("📊", "పోషక విలువలు", "కేలరీలు, చక్కెర, కొవ్వు, ప్రోటీన్ వంటి వివరాలను అర్థం చేసుకోండి."),
            ("⚠️", "అలర్జీ గుర్తింపు", "సంభావ్య అలర్జీ పదార్థాలను గుర్తించండి."),
            ("🔍", "పదార్థాల విశ్లేషణ", "ఆహార పదార్థాల జాబితాను పరిశీలించి హెచ్చరికలను తెలుసుకోండి."),
            ("🛡️", "ఫుడ్ క్లెయిమ్‌ల పరిశీలన", "లేబుల్‌లోని సమాచారంతో ఉత్పత్తి క్లెయిమ్‌లను పరిశీలించండి."),
            ("🤖", "AI ఫుడ్ అసిస్టెంట్", "ఫుడ్ లేబుళ్లు మరియు పోషకాల గురించి ప్రశ్నలు అడగండి.")
        ],
        "how": "ఇది ఎలా పనిచేస్తుంది?",
        "how_desc": "మీ ప్యాకేజ్డ్ ఫుడ్‌ను అర్థం చేసుకోవడానికి నాలుగు సులభమైన దశలు.",
        "steps": [
            ("01", "అప్‌లోడ్", "ఆహార ప్యాకెట్ లేబుల్ ఫోటోను అప్‌లోడ్ చేయండి."),
            ("02", "టెక్స్ట్ పొందండి", "OCR సాంకేతికతతో ముద్రించిన వివరాలను పొందండి."),
            ("03", "విశ్లేషించండి", "పదార్థాలు మరియు అలర్జీ సూచనలను పరిశీలించండి."),
            ("04", "అర్థం చేసుకోండి", "అందుబాటులో ఉన్న సమాచారాన్ని చూసి సరైన నిర్ణయం తీసుకోండి.")
        ],
        "brandline": "స్మార్ట్ ఫుడ్ లేబుల్ ఇంటెలిజెన్స్",
        "branddesc": "పదార్థాలను తెలుసుకోండి. పోషక విలువలను అర్థం చేసుకోండి. సరైన ఎంపిక చేసుకోండి.",
        "disclaimer": "గమనిక: ఈ సాధనం లేబుళ్లను చదివేటప్పుడు తప్పులు చేయవచ్చు. అసలు ప్యాకెట్‌పై ఉన్న వివరాలను పరిశీలించండి. ఇది వైద్య సలహాకు ప్రత్యామ్నాయం కాదు."
    }
}


# ============================================================
# REAL PACKAGED PRODUCT IMAGES
# ============================================================

PRODUCT_GALLERY = [
    {
        "image": "https://www.bbassets.com/media/uploads/p/l/20004325_14-uncle-chips-uncle-chips-potato-chips-plain-salted-flavour.jpg",
        "description": "Packaged potato chips pouch."
    },
    {
        "image": "https://www.cremica.in/storage/productimages/170772424923.png",
        "description": "Packaged Marie biscuit packet."
    },
    {
        "image": "https://bagrrys.com/cdn/shop/files/Lawrence-Mills-Corn-Flakes-500-gmpost2.jpg?v=1706785113&width=1500",
        "description": "Packaged breakfast cornflakes."
    },
    {
        "image": "https://woktok.com/cdn/shop/files/Wok_Tok_Masala_Listing_Banner_01.jpg?v=1758107880",
        "description": "Instant noodles packet."
    },

    {
    "image": "https://cdn.grofers.com/da/cms-assets/cms/product/rc-upload-1771395208762-1192.jpg",
    "description": "Packaged chocolate bar."
   },

    {
        "image": "https://prod-migrosindustrie-data.storage.googleapis.com/files/20230112005052/Getranke-1-1024x1024.png",
        "description": "Packaged drinks and beverage cartons."
    }
]


# ============================================================
# GEMINI FOOD LABEL EXTRACTION
# ============================================================

def parse_gemini_json(text):

    if not text:
        raise ValueError("Gemini returned an empty response.")

    cleaned = text.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(r"\s*```$", "", cleaned)

    first = cleaned.find("{")
    last = cleaned.rfind("}")

    if first < 0 or last < first:
        raise ValueError("Gemini response did not contain valid JSON.")

    return json.loads(cleaned[first:last + 1])


def gemini_extract_food_label(ocr_text):

    prompt = f"""
You are a careful packaged-food label data extractor.

Use ONLY the OCR text supplied below.
Do not use outside knowledge to fill missing product details.
Do not guess nutrition values, units, brand, serving size, or claims.

If a value is not clearly present, use null or an empty list.
Preserve nutrient values and units exactly as printed.

Return ONLY one valid JSON object with this schema:

{{
  "product_name": null,
  "brand": null,
  "serving_size": null,
  "ingredients": [],
  "nutrition_facts": {{}},
  "marketing_claims": [],
  "unclear_fields": [],
  "notes": ""
}}

OCR TEXT START
{ocr_text}
OCR TEXT END
"""

    client = get_gemini_client()

    response = client.models.generate_content(
        model=get_gemini_model(),
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )

    data = parse_gemini_json(response.text or "")

    data.setdefault("product_name", None)
    data.setdefault("brand", None)
    data.setdefault("serving_size", None)
    data.setdefault("ingredients", [])
    data.setdefault("nutrition_facts", {})
    data.setdefault("marketing_claims", [])
    data.setdefault("unclear_fields", [])
    data.setdefault("notes", "")

    if isinstance(data.get("ingredients"), str):
        data["ingredients"] = [
            x.strip()
            for x in data["ingredients"].split(",")
            if x.strip()
        ]

    if not isinstance(data.get("ingredients"), list):
        data["ingredients"] = []

    if not isinstance(data.get("nutrition_facts"), dict):
        data["nutrition_facts"] = {}

    if isinstance(data.get("marketing_claims"), str):
        data["marketing_claims"] = [data["marketing_claims"]]

    if not isinstance(data.get("marketing_claims"), list):
        data["marketing_claims"] = []

    if not isinstance(data.get("unclear_fields"), list):
        data["unclear_fields"] = []

    return data


# ============================================================
# SHOW STRUCTURED FOOD RESULT
# ============================================================

def show_structured_food_result(data):

    st.subheader("📦 Product Information")

    c1, c2, c3 = st.columns(3)

    c1.metric("Product", data.get("product_name") or "Not detected")
    c2.metric("Brand", data.get("brand") or "Not detected")
    c3.metric("Serving Size", data.get("serving_size") or "Not detected")

    st.subheader("🧾 Ingredients")

    ingredients = data.get("ingredients") or []

    if ingredients:
        st.dataframe(
            pd.DataFrame({
                "No.": range(1, len(ingredients) + 1),
                "Ingredient": ingredients
            }),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No ingredient list could be confidently extracted. Check the original packet.")

    st.subheader("📊 Nutrition Facts")

    nutrition = data.get("nutrition_facts") or {}

    if nutrition:
        rows = [
            {
                "Nutrient": str(k).replace("_", " ").title(),
                "Value on Label": v
            }
            for k, v in nutrition.items()
        ]

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Nutrition values were not clearly detected.")

    st.subheader("🏷️ Food Claims")

    claims = data.get("marketing_claims") or []

    if claims:
        st.dataframe(
            pd.DataFrame({"Claims found on label": claims}),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No marketing claims were clearly extracted.")

    if data.get("unclear_fields"):
        st.warning(
            "Some fields need manual checking: "
            + ", ".join(map(str, data["unclear_fields"]))
        )

    if data.get("notes"):
        st.caption(str(data["notes"]))


# ============================================================
# AUTHENTICATION HELPERS
# ============================================================

def go_to_auth(mode):
    st.session_state.auth_mode = mode
    st.rerun()


# ============================================================
# LANDING PAGE
# ============================================================

if st.session_state.user is None:

    copy = LANDING[st.session_state.language]

    # HEADER

    brand_col, right_col = st.columns(
        [2.5, 2.5],
        vertical_alignment="center"
    )

    with brand_col:

        logo_col, name_col = st.columns(
            [0.65, 4],
            vertical_alignment="center"
        )

        with logo_col:
            show_brand_mark(55)

        with name_col:
            st.markdown("## NutriGuard AI")
            st.caption(copy["brandline"])

    with right_col:

        lang_col, sign_col, signup_col = st.columns(
            [1.3, 1.1, 1.1],
            vertical_alignment="center"
        )

        with lang_col:
            chosen_language = st.selectbox(
                "Language",
                ["English", "తెలుగు"],
                index=["English", "తెలుగు"].index(
                    st.session_state.language
                ),
                key="landing_language_select",
                label_visibility="collapsed"
            )

        with sign_col:
            if st.button(
                copy["signin"],
                key="landing_sign_in",
                use_container_width=True
            ):
                go_to_auth("Login")

        with signup_col:
            if st.button(
                copy["signup"],
                key="landing_sign_up",
                use_container_width=True
            ):
                go_to_auth("Register")

    if chosen_language != st.session_state.language:
        st.session_state.language = chosen_language
        st.rerun()

    st.divider()

    # AUTHENTICATION PAGES

    if st.session_state.auth_mode != "Home":

        if st.button(copy["back"], key="auth_back_home"):
            st.session_state.auth_mode = "Home"
            st.session_state.reset_stage = "email"
            st.rerun()

        left, center, right = st.columns([1, 1.5, 1])

        with center:

            st.markdown('<div class="auth-card">', unsafe_allow_html=True)

            # SIGN UP PAGE

            if st.session_state.auth_mode == "Register":

                st.markdown("## " + copy["create"])
                st.caption("Create a new NutriGuard AI account.")

                with st.form("landing_register_form"):

                    name = st.text_input(t("name"))
                    email = st.text_input(t("email"))
                    password = st.text_input(
                        t("password"),
                        type="password"
                    )
                    confirm = st.text_input(
                        t("confirm"),
                        type="password"
                    )

                    submitted = st.form_submit_button(
                        copy["create_account"],
                        use_container_width=True
                    )

                if submitted:

                    if not all([
                        name.strip(),
                        email.strip(),
                        password,
                        confirm
                    ]):
                        st.error(t("complete"))

                    elif not re.match(
                        r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                        email.strip()
                    ):
                        st.error(t("valid_email"))

                    elif len(password) < 8:
                        st.error(t("password_length"))

                    elif password != confirm:
                        st.error(t("password_match"))

                    else:

                        success, message = register_user(
                            name.strip(),
                            email.strip().lower(),
                            password
                        )

                        if success:
                            st.success(message)
                            st.session_state.auth_mode = "Login"
                            st.rerun()
                        else:
                            st.error(message)

            # SIGN IN PAGE

            elif st.session_state.auth_mode == "Login":

                st.markdown("## " + copy["welcome_back"])
                st.caption("Sign in to access your NutriGuard AI dashboard.")

                with st.form("landing_login_form"):

                    email = st.text_input(
                        t("email"),
                        key="landing_login_email"
                    )

                    password = st.text_input(
                        t("password"),
                        type="password",
                        key="landing_login_password"
                    )

                    submitted = st.form_submit_button(
                        copy["signin"],
                        use_container_width=True
                    )

                if submitted:

                    account = login_user(
                        email.strip().lower(),
                        password
                    )

                    if account:
                        st.session_state.user = account
                        st.session_state.page = "Dashboard"
                        st.session_state.auth_mode = "Home"
                        st.rerun()
                    else:
                        st.error(copy["invalid_login"])

                if st.button(
                    t("forgot"),
                    key="forgot_password_button"
                ):
                    st.session_state.auth_mode = "Forgot"
                    st.session_state.reset_stage = "email"
                    st.rerun()

            # FORGOT PASSWORD - EMAIL PAGE

            elif st.session_state.auth_mode == "Forgot":

                st.markdown("## " + t("forgot"))
                st.write("Enter your registered email address to receive an OTP.")

                if not RESET_AVAILABLE:
                    st.error(t("reset_unavailable"))

                else:

                    with st.form("forgot_email_form"):

                        reset_email = st.text_input(
                            t("email"),
                            value=st.session_state.reset_email
                        )

                        send = st.form_submit_button(
                            t("send_otp"),
                            use_container_width=True
                        )

                    if send:

                        if not re.match(
                            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                            reset_email.strip()
                        ):
                            st.error(t("valid_email"))

                        else:

                            success, message = create_password_reset(
                                reset_email.strip().lower()
                            )

                            st.session_state.reset_email = reset_email.strip().lower()

                            if success:
                                st.success(t("otp_sent"))
                                st.session_state.auth_mode = "VerifyOTP"
                                st.rerun()
                            else:
                                st.error(message)

            # VERIFY OTP PAGE

            elif st.session_state.auth_mode == "VerifyOTP":

                st.markdown("## " + t("verify_otp"))
                st.caption(
                    "OTP sent to: " + st.session_state.reset_email
                )

                with st.form("verify_otp_form"):

                    otp = st.text_input(
                        t("otp"),
                        max_chars=6
                    )

                    verify = st.form_submit_button(
                        t("verify_otp"),
                        use_container_width=True
                    )

                if verify:

                    success, message = verify_reset_otp(
                        st.session_state.reset_email,
                        otp.strip()
                    )

                    if success:
                        st.success(message)
                        st.session_state.auth_mode = "ResetPassword"
                        st.rerun()
                    else:
                        st.error(message)

                if st.button(
                    "Resend OTP",
                    key="resend_otp_button"
                ):

                    success, message = create_password_reset(
                        st.session_state.reset_email
                    )

                    if success:
                        st.success(t("otp_sent"))
                    else:
                        st.warning(message)

            # SET NEW PASSWORD PAGE

            elif st.session_state.auth_mode == "ResetPassword":

                st.markdown("## " + t("reset_password"))

                with st.form("new_password_form"):

                    new_password = st.text_input(
                        t("new_password"),
                        type="password"
                    )

                    confirm_password = st.text_input(
                        t("confirm"),
                        type="password"
                    )

                    reset = st.form_submit_button(
                        t("reset_password"),
                        use_container_width=True
                    )

                if reset:

                    if len(new_password) < 8:
                        st.error(t("password_length"))

                    elif new_password != confirm_password:
                        st.error(t("password_match"))

                    else:

                        success, message = reset_password(
                            st.session_state.reset_email,
                            new_password
                        )

                        if success:
                            st.success(t("password_reset"))
                            st.session_state.auth_mode = "Login"
                            st.session_state.reset_email = ""
                            st.rerun()
                        else:
                            st.error(message)

            st.markdown('</div>', unsafe_allow_html=True)

        st.stop()

    # ========================================================
    # HERO SECTION
    # ========================================================

    hero_left, hero_right = st.columns(
        [1.05, 1],
        gap="large",
        vertical_alignment="center"
    )

    with hero_left:

        st.markdown(
            f"""
            <div class="hero-box">
                <div class="hero-tag">{copy["tag"]}</div>
                <div class="hero-title">{copy["hero_title"]}</div>
                <div class="hero-description">{copy["hero_desc"]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            copy["get_started"],
            key="landing_get_started",
            type="primary"
        ):
            go_to_auth("Register")

    with hero_right:

        # One combined collage showing different packaged categories
        st.markdown(
            f"""
            <div class="hero-collage">
                <img src="{PRODUCT_GALLERY[0]['image']}" alt="Chips packet">
                <img src="{PRODUCT_GALLERY[1]['image']}" alt="Biscuit packet">
                <img src="{PRODUCT_GALLERY[2]['image']}" alt="Cereal packet">
                <img src="{PRODUCT_GALLERY[3]['image']}" alt="Noodles packet">
                <img src="{PRODUCT_GALLERY[4]['image']}" alt="Chocolate packet">
                <img src="{PRODUCT_GALLERY[5]['image']}" alt="Packaged drinks">
            </div>
            """,
            unsafe_allow_html=True
        )

        st.caption(copy["hero_caption"])

    st.divider()

    # ========================================================
    # EXPLORE PACKAGED FOODS
    # ========================================================

    st.markdown(
        f'<div class="section-title">{copy["explore"]}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="section-description">{copy["explore_desc"]}</div>',
        unsafe_allow_html=True
    )

    categories = copy["categories"]

    for start in range(0, len(categories), 3):

        cols = st.columns(3, gap="large")

        for j, col in enumerate(cols):

            index = start + j

            if index >= len(categories):
                break

            name, description, emoji = categories[index]
            product_data = PRODUCT_GALLERY[index]

            with col:

                st.markdown(
                    f"""
                    <div class="food-category-card">
                        <img
                            class="food-category-image"
                            src="{product_data['image']}"
                            alt="{name}"
                        >
                        <h3>{name}</h3>
                        <p>{description}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    st.divider()

    # ========================================================
    # FEATURES
    # ========================================================

    st.markdown(
        f'<div class="section-title">{copy["offers"]}</div>',
        unsafe_allow_html=True
    )

    st.write(copy["offers_desc"])

    for start in range(0, len(copy["features"]), 3):

        cols = st.columns(3, gap="medium")

        for j, col in enumerate(cols):

            index = start + j

            if index >= len(copy["features"]):
                break

            icon, title, description = copy["features"][index]

            with col:

                st.markdown(
                    f"""
                    <div class="feature-card">
                        <div style="font-size:30px">{icon}</div>
                        <h3>{title}</h3>
                        <p>{description}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    st.divider()

    # ========================================================
    # HOW IT WORKS
    # ========================================================

    st.markdown(
        f'<div class="section-title">{copy["how"]}</div>',
        unsafe_allow_html=True
    )

    st.write(copy["how_desc"])

    step_cols = st.columns(4, gap="medium")

    for i, col in enumerate(step_cols):

        number, title, description = copy["steps"][i]

        with col:

            st.markdown(
                f"""
                <div class="step-card">
                    <div class="step-number">{number}</div>
                    <h3>{title}</h3>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    # ========================================================
    # FOOTER
    # ========================================================

    st.markdown(
        f"""
        <div class="footer-box">
            <h2>🥗 NutriGuard AI</h2>
            <h3>{copy["brandline"]}</h3>
            <p>{copy["branddesc"]}</p>
            <p>{copy["disclaimer"]}</p>
            <hr>
            <p>{t("footer")}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.stop()


# ============================================================
# LOGGED-IN USER
# ============================================================

user = st.session_state.user
LANG = st.session_state.language == "తెలుగు"


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

page_keys = [
    "Dashboard",
    "scanner",
    "health",
    "alerts",
    "alternatives",
    "assistant",
    "care",
    "bmi",
    "history",
    "about"
]

page_labels = {
    "Dashboard": t("dashboard"),
    "scanner": t("scanner"),
    "health": t("health"),
    "alerts": t("alerts"),
    "alternatives": t("alternatives"),
    "assistant": t("assistant"),
    "care": t("care"),
    "bmi": t("insights"),
    "history": t("history"),
    "about": t("about")
}

with st.sidebar:

    logo_col, user_col = st.columns(
        [0.8, 4],
        vertical_alignment="center"
    )

    with logo_col:
        show_brand_mark(48)

    with user_col:
        st.markdown("## NutriGuard AI")

    if LANG:
        st.write(f"స్వాగతం, **{user['name']}**")
    else:
        st.write(f"Welcome, **{user['name']}**")

    language = st.selectbox(
        t("language"),
        ["English", "తెలుగు"],
        index=["English", "తెలుగు"].index(
            st.session_state.language
        ),
        key="sidebar_language_select"
    )

    if language != st.session_state.language:
        st.session_state.language = language
        st.rerun()

    st.divider()

    current_key = st.session_state.page

    selected_label = st.radio(
        t("navigation"),
        [page_labels[k] for k in page_keys],
        index=(
            page_keys.index(current_key)
            if current_key in page_keys
            else 0
        )
    )

    selected_key = next(
        k for k in page_keys
        if page_labels[k] == selected_label
    )

    st.session_state.page = selected_key

    if st.button(
        t("logout"),
        use_container_width=True,
        key="sidebar_logout_button"
    ):
        st.session_state.user = None
        st.session_state.page = "Dashboard"
        st.session_state.last_analysis = None
        st.session_state.last_ocr_text = ""
        st.session_state.auth_mode = "Home"
        st.rerun()


page = st.session_state.page


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    logo_col, title_col = st.columns(
        [0.7, 5],
        vertical_alignment="center"
    )

    with logo_col:
        show_brand_mark(58)

    with title_col:
        st.title("NutriGuard AI")

    st.subheader(t("welcome"))
    st.write(t("dashboard_text"))

    st.divider()

    cards = [
        "scanner",
        "health",
        "alerts",
        "alternatives",
        "assistant",
        "care",
        "bmi",
        "history"
    ]

    cols = st.columns(2)

    for i, key in enumerate(cards):

        with cols[i % 2]:

            if st.button(
                page_labels[key],
                use_container_width=True,
                key=f"dash_{key}"
            ):
                st.session_state.page = key
                st.rerun()


# ============================================================
# FOOD SCANNER
# ============================================================

elif page == "scanner":

    st.title("📷 " + t("scanner"))
    st.caption(t("scanner_help"))

    uploaded = st.file_uploader(
        t("upload"),
        type=["png", "jpg", "jpeg"],
        key="food_packet_uploader"
    )

    if uploaded:

        st.image(
            uploaded,
            caption=t("uploaded"),
            use_container_width=True
        )

        if st.button(
            t("analyze"),
            key="analyze_food_packet_button",
            type="primary"
        ):

            try:

                uploaded.seek(0)

                with st.spinner("Reading the packet with OCR and Gemini AI..."):

                    ocr_text = extract_text(uploaded)

                    if not ocr_text or not ocr_text.strip():
                        st.warning(t("no_text"))

                    else:

                        profile = get_health_profile(user["id"])
                        allergies = profile[1] if profile else ""

                        try:
                            structured = gemini_extract_food_label(ocr_text)
                            gemini_used = True

                        except Exception as gemini_error:

                            structured = {
                                "product_name": None,
                                "brand": None,
                                "serving_size": None,
                                "ingredients": [],
                                "nutrition_facts": {},
                                "marketing_claims": [],
                                "unclear_fields": [
                                    "Gemini extraction unavailable"
                                ],
                                "notes": (
                                    "Structured extraction could not be "
                                    f"completed: {gemini_error}"
                                )
                            }

                            gemini_used = False

                        ingredient_result = analyze_ingredients(
                            ocr_text,
                            allergies
                        )

                        structured["allergens"] = ingredient_result.get("allergens", [])
                        structured["personal_alerts"] = ingredient_result.get("personal_alerts", [])
                        structured["warnings"] = ingredient_result.get("warnings", [])
                        structured["raw_text"] = ocr_text

                        st.session_state.last_analysis = structured
                        st.session_state.last_ocr_text = ocr_text

                if ocr_text and ocr_text.strip():

                    st.success(t("scan_done"))

                    if gemini_used:
                        st.caption(t("gemini_structured"))
                    else:
                        st.warning(t("gemini_fallback"))

                    show_structured_food_result(structured)

                    st.subheader("⚠️ " + t("safety_check"))

                    if structured["personal_alerts"]:
                        st.error(
                            "Possible match with your saved allergies: "
                            + ", ".join(structured["personal_alerts"])
                        )
                    else:
                        st.success(t("no_personal"))

                    st.markdown("**" + t("other_detected") + "**")

                    if structured["allergens"]:
                        st.dataframe(
                            pd.DataFrame({
                                "Detected allergen": structured["allergens"]
                            }),
                            use_container_width=True,
                            hide_index=True
                        )
                    else:
                        st.info(t("none"))

                    st.markdown("**" + t("ingredient_warnings") + "**")

                    if structured["warnings"]:
                        st.dataframe(
                            pd.DataFrame({
                                "Potential warning": structured["warnings"]
                            }),
                            use_container_width=True,
                            hide_index=True
                        )
                    else:
                        st.info(t("no_warnings"))

                    if profile and profile[0]:

                        st.subheader(t("recommendations"))

                        recs = health_recommendations(
                            profile[0] or "",
                            ocr_text
                        )

                        for item in translate_dynamic(recs):
                            st.write("•", item)

                    with st.expander(t("ocr_original")):
                        st.text(ocr_text)

                    save_scan(
                        user["id"],
                        structured.get("product_name") or "Scanned food packet",
                        ocr_text,
                        json.dumps(structured, ensure_ascii=False)
                    )

                    st.success(t("saved"))

            except Exception as exc:
                st.error(f"{t('scan_error')}: {exc}")


# ============================================================
# HEALTH PROFILE
# ============================================================

elif page == "health":

    st.title("❤️ " + t("health"))

    profile = get_health_profile(user["id"])

    conditions = st.text_area(
        t("conditions"),
        value=profile[0] if profile else ""
    )

    allergies = st.text_area(
        t("allergies"),
        value=profile[1] if profile else ""
    )

    preferences = st.text_area(
        t("preferences"),
        value=profile[2] if profile else ""
    )

    consent = st.checkbox(t("consent"))

    if st.button(t("save_profile"), key="save_health_profile_button"):

        if consent:

            save_health_profile(
                user["id"],
                conditions,
                allergies,
                preferences
            )

            st.success(t("profile_saved"))

        else:
            st.warning(t("consent_needed"))


# ============================================================
# ALLERGEN ALERTS
# ============================================================

elif page == "alerts":

    st.title("⚠️ " + t("alerts"))

    profile = get_health_profile(user["id"])
    allergies = profile[1] if profile else ""

    st.write(t("saved_allergies"))
    st.write(allergies or t("no_allergies"))

    st.info(t("allergy_note"))


# ============================================================
# FOOD ALTERNATIVES
# ============================================================

elif page == "alternatives":

    st.title("🥦 " + t("alternatives"))

    food = st.text_input(t("food_input"))

    if st.button(
        t("find_alts"),
        key="find_food_alternatives_button"
    ) and food.strip():

        try:

            alternatives = get_alternatives(food)

            st.subheader(t("suggestions"))

            for item in translate_dynamic(alternatives):
                st.write("✅", item)

        except Exception as exc:
            st.error(str(exc))


# ============================================================
# AI FOOD ASSISTANT
# ============================================================

elif page == "assistant":

    st.title("🤖 " + t("assistant"))

    question = st.text_area(
        t("ask_question"),
        key="typed_food_question"
    )

    if st.button(
        t("ask"),
        key="text_assistant_ask",
        type="primary"
    ) and question.strip():

        try:

            prompt = (
                "You are NutriGuard AI, a careful packaged-food label "
                "and nutrition assistant. Answer the user's question "
                "clearly and practically. Use the scanned product details "
                "only when available. Never invent product-specific "
                "nutrition values. Do not diagnose disease or replace "
                "a clinician. For severe allergic reaction symptoms, "
                "advise immediate emergency medical help. Reply in "
                + ("Telugu" if LANG else "English")
                + ".\nCurrent scanned product context: "
                + json.dumps(
                    st.session_state.last_analysis or {},
                    ensure_ascii=False
                )
                + "\nUser BMI context: "
                + json.dumps(
                    st.session_state.last_bmi or {},
                    ensure_ascii=False
                )
                + "\nUse the BMI context only if the question is about BMI, weight, or general nutrition. BMI is not a diagnosis."
                + "\nUser question: "
                + question
            )

            response = get_gemini_client().models.generate_content(
                model=get_gemini_model(),
                contents=prompt
            )

            answer = (response.text or "").strip()

            if not answer:
                raise ValueError("Gemini returned an empty answer.")

            st.markdown("### " + t("answer"))
            st.write(answer)

        except Exception as exc:

            st.error(f"Gemini AI could not answer: {exc}")

            try:
                fallback_answer = food_assistant(question)
                translated = translate_dynamic([fallback_answer])
                st.info(translated[0])

            except Exception:
                st.warning(t("assistant_error"))

    
    st.divider()

    st.subheader("🎙️ " + t("voice_title"))
    st.caption(t("voice_help"))

    audio = st.audio_input(
        t("record"),
        key="food_voice_question"
    )

    if audio is not None:

        st.audio(audio)

        if st.button(
            t("send_voice"),
            key="voice_assistant_ask",
            type="primary"
        ):

            try:

                if types is None:
                    raise RuntimeError(
                        "Google GenAI audio support is not installed. "
                        "Run: pip install -U google-genai"
                    )

                audio_bytes = audio.getvalue()
                mime_type = audio.type or "audio/wav"

                audio_part = types.Part.from_bytes(
                    data=audio_bytes,
                    mime_type=mime_type
                )

                analysis_context = json.dumps(
                    st.session_state.last_analysis or {},
                    ensure_ascii=False
                )

                bmi_context = json.dumps(
                    st.session_state.last_bmi or {},
                    ensure_ascii=False
                )

                voice_prompt = (
                    "You are NutriGuard AI, a helpful food and nutrition assistant. "
                    "Listen carefully to the attached audio. "
                    "Identify the user's spoken question and answer it. "
                    "The user may speak Telugu or English. "
                    "If the user speaks Telugu, answer completely in natural Telugu. "
                    "If the user speaks English, answer in English. "
                    "Keep the answer clear and easy to understand. "
                    "Use the packaged-food context only when relevant. "
                    "Never invent nutrition values or medical facts. "
                    "Do not diagnose diseases. "
                    "If the audio is unclear, explain that it could not be understood. "
                    "Do not diagnose disease or give a medical treatment plan. "
                    "Use BMI context only when the question is about BMI, weight, or general nutrition. "
                    "BMI is a screening measure, not a diagnosis. "
                    "Current food context: "
                    + analysis_context
                    + "\nCurrent BMI context: "
                    + bmi_context
                    + '\nReturn only valid JSON with exactly these keys: '
                    '{"question":"transcribed question",'
                    '"answer":"helpful answer"}.'
                )

                with st.spinner("Gemini is listening to your question..."):

                    response = get_gemini_client().models.generate_content(
                        model=get_gemini_model(),
                        contents=[
                            voice_prompt,
                            audio_part
                        ],
                        config={
                            "response_mime_type": "application/json"
                        }
                    )

                    voice_result = parse_gemini_json(
                        response.text or ""
                    )

                spoken_question = str(
                    voice_result.get("question") or ""
                ).strip()

                spoken_answer = str(
                    voice_result.get("answer") or ""
                ).strip()

                st.subheader(t("voice_answer"))

                if spoken_question:
                    st.markdown("**You asked:**")
                    st.write(spoken_question)

                if spoken_answer:

                    st.markdown("**NutriGuard AI:**")
                    st.write(spoken_answer)

                    # Detect answer language
                    is_telugu = bool(
                        re.search(
                            r"[\u0C00-\u0C7F]",
                            spoken_answer
                        )
                    )

                    tts_language = "te" if is_telugu else "en"

                    try:

                        with st.spinner("Preparing voice answer..."):

                            tts = gTTS(
                                text=spoken_answer,
                                lang=tts_language,
                                slow=False
                            )

                            audio_output = BytesIO()

                            tts.write_to_fp(audio_output)

                            audio_output.seek(0)

                        st.markdown("### 🔊 Voice Answer")

                        st.audio(
                            audio_output.getvalue(),
                            format="audio/mp3",
                            autoplay=True
                        )

                    except Exception as tts_error:

                        st.warning(
                            "Text answer is available, but voice playback "
                            "could not be generated. Please check your "
                            f"internet connection. Details: {tts_error}"
                        )

                else:
                    st.warning(t("voice_unclear"))

            except Exception as exc:

                st.error(f"{t('voice_error')}: {exc}")
                st.caption(t("voice_help_note"))

    else:
        st.caption(t("voice_empty"))



# ============================================================
# ALLERGY CARE
# ============================================================

elif page == "care":

    st.title("🚑 " + t("care"))

    st.error(t("emergency"))

    st.subheader(t("first_aid"))

    for key in [
        "stop_food",
        "mild",
        "worsen",
        "remedies",
        "plan"
    ]:
        st.write("• " + t(key))

    st.subheader(t("medical_help"))

    city = st.text_input(t("city"))

    st.write(t("map_note"))

    if city.strip():

        maps_url = (
            "https://www.google.com/maps/search/hospitals+near+"
            + quote_plus(city)
        )

        st.link_button(
            t("hospital_search"),
            maps_url
        )


# ============================================================
# BMI CALCULATOR
# ============================================================

elif page == "bmi":

    st.title("⚖️ " + t("insights"))

    st.write(t("bmi_note"))

    with st.form("bmi_calculator_form"):

        height_cm = st.number_input(
            t("bmi_height"),
            min_value=50.0,
            max_value=250.0,
            value=165.0,
            step=0.5
        )

        weight_kg = st.number_input(
            t("bmi_weight"),
            min_value=10.0,
            max_value=300.0,
            value=60.0,
            step=0.5
        )

        calculate = st.form_submit_button(
            t("bmi_calculate"),
            type="primary",
            use_container_width=True
        )

    if calculate:

        if height_cm <= 0 or weight_kg <= 0:
            st.error(t("bmi_invalid"))
        else:
            height_m = height_cm / 100
            bmi_value = round(weight_kg / (height_m ** 2), 1)

            if bmi_value < 18.5:
                category_key = "bmi_underweight"
            elif bmi_value < 25:
                category_key = "bmi_normal"
            elif bmi_value < 30:
                category_key = "bmi_overweight"
            else:
                category_key = "bmi_obesity"

            category_english = {
                "bmi_underweight": "Underweight",
                "bmi_normal": "Normal weight",
                "bmi_overweight": "Overweight",
                "bmi_obesity": "Obesity"
            }[category_key]

            st.session_state.last_bmi = {
                "height_cm": height_cm,
                "weight_kg": weight_kg,
                "bmi": bmi_value,
                "category": category_english,
                "category_key": category_key
            }

    if st.session_state.last_bmi:

        result_col, category_col = st.columns(2)

        result_col.metric(
            t("bmi_value"),
            st.session_state.last_bmi["bmi"]
        )

        category_col.metric(
            t("bmi_category"),
            t(st.session_state.last_bmi["category_key"])
        )

        st.caption(
            "You can ask the AI Food Assistant about this BMI result."
            if not LANG else
            "ఈ BMI ఫలితం గురించి AI ఫుడ్ అసిస్టెంట్‌ను ప్రశ్నించవచ్చు."
        )


# ============================================================
# ANALYSIS HISTORY
# ============================================================

elif page == "history":

    st.title("📁 " + t("history"))

    history = get_history(user["id"])

    if not history:

        st.info(t("no_history"))

    else:

        for item in history:

            scan_id, food, ingredients, result, created = item

            with st.expander(f"{food} - {created}"):

                st.write(ingredients)
                st.write(result)

                if st.button(
                    t("delete"),
                    key=f"delete_{scan_id}"
                ):

                    delete_scan(
                        scan_id,
                        user["id"]
                    )

                    st.rerun()

        if st.button(
            t("clear"),
            key="clear_scan_history_button"
        ):
            st.session_state.confirm_clear = True

        if st.session_state.confirm_clear:

            st.warning(t("confirm_clear"))

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    t("yes_clear"),
                    key="confirm_clear_history_button"
                ):

                    clear_history(user["id"])
                    st.session_state.confirm_clear = False
                    st.rerun()

            with col2:

                if st.button(
                    t("cancel"),
                    key="cancel_clear_history_button"
                ):

                    st.session_state.confirm_clear = False
                    st.rerun()


# ============================================================
# ABOUT
# ============================================================

elif page == "about":

    st.title("About NutriGuard AI")

    st.write(t("about_intro"))

    st.subheader(t("features"))

    for key in [
        "scanner",
        "health",
        "alerts",
        "alternatives",
        "assistant",
        "care",
        "insights",
        "history"
    ]:
        st.write("• " + t(key))


# ============================================================
# FOOTER
# ============================================================

st.divider()
st.caption(t("footer"))