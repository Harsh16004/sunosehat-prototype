"""Strictly grounded, non-improvising Q&A engine for SunoSehat.

Core safety rule:
SunoSehat NEVER improvises medical advice. Every answer must come directly
from the clinician-confirmed visit record. Anything outside the record
triggers a clear refusal directing the patient back to the clinic.
"""

from language_engine import _format_date_human, _localize_text

INTENT_KEYWORDS = {
    "medicine_timing": [
        # English / Romanized Hindi-Bhojpuri-Bengali-Odia
        "dawai", "dawa", "tablet", "goli", "medicine", "dose", "kab", "kitni",
        "kitna", "subah", "raat", "khali pet", "timing", "when", "how many",
        "osudh", "aushadha", "kokhon", "kete", "khane ke baad", "pehle",
        # Devanagari (Hindi & Bhojpuri)
        "दवाई", "दवा", "दवाइयां", "दवाइयाँ", "गोली", "टैबलेट", "खुराक",
        "कब", "कितनी", "कितना", "सुबह", "रात", "खाली पेट", "खाने के बाद",
        "पहले", "समय", "लेनी", "लेना", "खाना है", "कइसे", "लेवे",
        # Bengali
        "ওষুধ", "বড়ি", "ট্যাবলেট", "কখন", "কতগুলো", "সকালে", "রাতে", "খালি পেটে",
        # Odia
        "ଔଷଧ", "ବଟିକା", "କେତେବେଳେ", "ସକାଳେ", "ରାତିରେ", "ଖାଲି ପେଟରେ",
    ],
    "food_diet": [
        # English / Romanized
        "khana", "kha", "roti", "chawal", "rice", "dal", "doodh", "milk",
        "anda", "egg", "meetha", "sugar", "cheeni", "sharab", "alcohol",
        "parhez", "avoid", "eat", "food", "diet", "khabar", "khai", "khadya",
        # Devanagari (Hindi & Bhojpuri)
        "खाना", "खा", "खाऊं", "खाऊँ", "खा सकते", "खा सकती", "रोटी", "चावल",
        "भात", "दाल", "दूध", "अंडा", "मीठा", "चीनी", "शराब", "तंबाकू",
        "परहेज", "बचना", "क्या खाएं", "का खा",
        # Bengali
        "খাবার", "খেতে", "রুটি", "ভাত", "ডাল", "দুধ", "ডিম", "মিষ্টি", "চিনি", "মদ",
        # Odia
        "ଖାଦ୍ୟ", "ଖାଇପାରିବି", "ରୁଟି", "ଭାତ", "ଡାଲି", "କ୍ଷୀର", "ଅଣ୍ଡା", "ମିଠା", "ଚିନି",
    ],
    "warning_signs": [
        # English / Romanized
        "khatra", "warning", "emergency", "hospital", "ulti", "vomit",
        "peela", "jaundice", "chakkar", "paseena", "bukhar", "fever",
        "rash", "side effect", "dikkat", "problem", "bipod", "lakhon",
        # Devanagari (Hindi & Bhojpuri)
        "खतरा", "खतरे", "लक्षण", "निशानी", "अस्पताल", "उल्टी", "पीला",
        "पीलिया", "चक्कर", "पसीना", "बुखार", "दिक्कत", "परेशानी", "इमरजेंसी",
        # Bengali
        "বিপদ", "বিপদের", "লক্ষণ", "হাসপাতাল", "বমি", "জন্ডিস", "মাথা ঘোরা", "জ্বর",
        # Odia
        "ବିପଦ", "ଲକ୍ଷଣ", "ଡାକ୍ତରଖାନା", "ବାନ୍ତି", "କାମଳ", "ମୁଣ୍ଡ ବୁଲାଇବା", "ଜ୍ୱର",
    ],
    "next_visit": [
        # English / Romanized
        "agli", "next", "visit", "mulaqat", "date", "tarikh", "kab aana",
        "follow up", "followup", "jaanch", "test", "poroborti", "parabarti",
        # Devanagari (Hindi & Bhojpuri)
        "अगली", "अगिला", "मुलाकात", "तारीख", "कब आना", "जांच", "जाँच",
        "दिखाना", "देखावे", "दोबारा", "फिर कब",
        # Bengali
        "পরবর্তী", "তারিখ", "কবে আসতে", "চেকআপ", "ভিজিট",
        # Odia
        "ପରବର୍ତ୍ତୀ", "ତାରିଖ", "କେବେ ଆସିବି", "ସାକ୍ଷାତ", "ପରୀକ୍ଷା",
    ],
    "stop_or_double": [
        # English / Romanized
        "band", "stop", "chhod", "skip", "bhool", "double", "theek ho gaya",
        "better", "achha lag", "miss",
        # Devanagari (Hindi & Bhojpuri)
        "बंद", "छोड़", "भूल", "दोगुनी", "दुगना", "डबल", "ठीक हो",
        "अच्छा लग", "रोक", "बंद कर",
        # Bengali
        "বন্ধ", "ছেড়ে", "ভুলে", "ডবল", "সুস্থ",
        # Odia
        "ବନ୍ଦ", "ଛାଡ଼ି", "ଭୁଲି", "ଦୁଇଗୁଣ", "ଭଲ ଲାଗୁଛି",
    ],
}


REFUSAL_MESSAGES = {
    "hindi": (
        "डॉक्टर ने इस बारे में आपकी इस पर्ची में कुछ नहीं लिखा है। "
        "सुनोसेहत अपनी तरफ से नई चिकित्सा सलाह नहीं देता। "
        "कृपया अपने डॉक्टर, नर्स या नजदीकी स्वास्थ्य केंद्र से पूछें।"
    ),
    "bhojpuri": (
        "डॉक्टर एह बारे में रउआ पर्चा में कुछ नइखन लिखले। "
        "सुनोसेहत अपना मन से कवनो नया सलाह ना देवेला। "
        "कृपया डॉक्टर भा नजदीकी अस्पताल के नर्स से पूछीं।"
    ),
    "bengali": (
        "ডাক্তার এই বিষয়ে আপনার প্রেসক্রিপশনে কিছু লেখেননি। "
        "সুনোসেহাত নিজে থেকে নতুন কোনো চিকিৎসা পরামর্শ দেয় না। "
        "অনুগ্রহ করে আপনার ডাক্তার বা নার্সকে জিজ্ঞাসা করুন।"
    ),
    "odia": (
        "ଡାକ୍ତର ଏହି ବିଷୟରେ ଆପଣଙ୍କ ପ୍ରେସକ୍ରିପସନରେ କିଛି ଲେଖିନାହାନ୍ତି। "
        "ସୁନୋସେହତ ନିଜ ତରଫରୁ କୌଣସି ନୂତନ ପରାମର୍ଶ ଦିଏ ନାହିଁ। "
        "ଦୟାକରି ଆପଣଙ୍କ ଡାକ୍ତର କିମ୍ବା ନର୍ସଙ୍କୁ ପଚାରନ୍ତୁ।"
    ),
    "english": (
        "The doctor did not include instructions about this in your confirmed visit record. "
        "SunoSehat never improvises medical advice. Please ask your doctor, nurse, or local health worker."
    ),
}


def _format_date(date_str: str) -> str:
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d %B %Y")
    except Exception:
        return date_str or "not recorded"


def _detect_intent(question: str) -> str | None:
    q = (question or "").lower()
    scores = {}
    for intent, words in INTENT_KEYWORDS.items():
        score = sum(1 for w in words if w in q)
        if score > 0:
            scores[intent] = score
    if not scores:
        return None
    return max(scores, key=scores.get)


def answer_patient_question(visit: dict, question: str, lang: str | None = None) -> dict:
    """Answer a patient's question strictly from the confirmed visit record."""
    target = (lang or visit.get("language") or "hindi").lower()
    if target not in REFUSAL_MESSAGES:
        target = "hindi"

    if not visit.get("confirmed"):
        return {
            "grounded": False,
            "intent": "unconfirmed",
            "answer": "This visit record has not been confirmed by the doctor or nurse yet.",
            "source_field": "none",
        }

    intent = _detect_intent(question)
    if not intent:
        return {
            "grounded": False,
            "intent": "out_of_scope",
            "answer": REFUSAL_MESSAGES[target],
            "source_field": "none",
        }

    meds = visit.get("medicines", [])
    med_summary = "; ".join(
        f"{m['name']} ({_localize_text(m.get('dose', ''), target)}, {_localize_text(m.get('timing', ''), target)})"
        for m in meds
    )

    if intent == "medicine_timing":
        templates = {
            "hindi": f"आपकी पक्की की गई पर्ची के अनुसार दवा का समय यह है: {med_summary}।",
            "bhojpuri": f"रउआ पक्का पर्चा के हिसाब से दवाई अइसे लेवे के बा: {med_summary}।",
            "bengali": f"আপনার নিশ্চিত প্রেসক্রিপশন অনুযায়ী ওষুধের সময় হলো: {med_summary}।",
            "odia": f"ଆପଣଙ୍କ ନିଶ୍ଚିତ ପ୍ରେସକ୍ରିପସନ ଅନୁସାରେ ଔଷଧର ସମୟ ହେଉଛି: {med_summary}।",
            "english": f"According to your doctor's confirmed record, take your medicines as follows: {med_summary}.",
        }
        return {
            "grounded": True,
            "intent": intent,
            "answer": templates[target],
            "source_field": "medicines",
        }

    if intent == "food_diet":
        allowed = _localize_text(visit.get("diet_allowed", ""), target)
        avoid = _localize_text(visit.get("diet_avoid", ""), target)
        templates = {
            "hindi": f"डॉक्टर ने बताया है — आप यह खा सकते हैं: {allowed} और इससे परहेज करें: {avoid}",
            "bhojpuri": f"डॉक्टर बतवले बानी — रउआ ई खा सकत बानी: {allowed} आ एहसे बचे के बा: {avoid}",
            "bengali": f"ডাক্তার বলেছেন — আপনি খেতে পারবেন: {allowed} আর এড়িয়ে চলবেন: {avoid}",
            "odia": f"ଡାକ୍ତର କହିଛନ୍ତି — ଆପଣ ଏହା ଖାଇପାରିବେ: {allowed} ଏବଂ ଏହା ବର୍ଜନ କରିବେ: {avoid}",
            "english": f"Your doctor noted — You can eat: {allowed} Please avoid: {avoid}",
        }
        return {
            "grounded": True,
            "intent": intent,
            "answer": templates[target],
            "source_field": "diet_allowed + diet_avoid",
        }

    if intent == "warning_signs":
        warnings = _localize_text(visit.get("warning_signs", ""), target)
        templates = {
            "hindi": f"डॉक्टर के अनुसार ये खतरे के लक्षण हैं, दिखने पर तुरंत अस्पताल जाएँ: {warnings}",
            "bhojpuri": f"डॉक्टर के कहल ई खतरा के निशानी बा, दिखे त तुरंत अस्पताल जाईं: {warnings}",
            "bengali": f"ডাক্তারের মতে এইগুলো বিপদের লক্ষণ, দেখলে সাথে সাথে হাসপাতালে যান: {warnings}",
            "odia": f"ଡାକ୍ତରଙ୍କ ଅନୁସାରେ ଏଗୁଡ଼ିକ ବିପଦର ଲକ୍ଷଣ, ଦେଖାଗଲେ ତୁରନ୍ତ ଡାକ୍ତରଖାନା ଯାଆନ୍ତୁ: {warnings}",
            "english": f"Your doctor listed these warning signs — go to the hospital immediately if you see: {warnings}",
        }
        return {
            "grounded": True,
            "intent": intent,
            "answer": templates[target],
            "source_field": "warning_signs",
        }

    if intent == "next_visit":
        dt = _format_date_human(visit.get("next_visit_date", ""), target)
        extra = _localize_text(visit.get("extra_notes", ""), target)
        templates = {
            "hindi": f"आपकी अगली मुलाकात की तारीख {dt} है। विशेष बात: {extra}",
            "bhojpuri": f"रउआ अगिला जाँच के तारीख {dt} बा। जरूरी बात: {extra}",
            "bengali": f"আপনার পরবর্তী ভিজিটের তারিখ {dt}। জরুরি কথা: {extra}",
            "odia": f"ଆପଣଙ୍କ ପରବର୍ତ୍ତୀ ସାକ୍ଷାତ ତାରିଖ {dt} ଅଟେ। ଜରୁରୀ କଥା: {extra}",
            "english": f"Your next follow-up date is {dt}. Note from doctor: {extra}",
        }
        return {
            "grounded": True,
            "intent": intent,
            "answer": templates[target],
            "source_field": "next_visit_date",
        }

    if intent == "stop_or_double":
        extra = _localize_text(visit.get("extra_notes", ""), target)
        avoid = _localize_text(visit.get("diet_avoid", ""), target)
        templates = {
            "hindi": f"कृपया डॉक्टर से पूछे बिना दवा बंद न करें और न ही दोगुनी खुराक लें। डॉक्टर का निर्देश: {extra} ({avoid})",
            "bhojpuri": f"डॉक्टर से पूछले बिना दवाई बंद मत करीं आ ना दुगना गोली खाईं। डॉक्टर के बात: {extra}",
            "bengali": f"ডাক্তারকে জিজ্ঞাসা না করে ওষুধ বন্ধ করবেন না বা ডবল ডোজ খাবেন না। ডাক্তারের নির্দেশ: {extra}",
            "odia": f"ଡାକ୍ତରଙ୍କୁ ନ ପଚାରି ଔଷଧ ବନ୍ଦ କରନ୍ତୁ ନାହିଁ କିମ୍ବା ଦୁଇଗୁଣ ଡୋଜ୍ ଖାଆନ୍ତୁ ନାହିଁ। ଡାକ୍ତରଙ୍କ ନିର୍ଦ୍ଦେଶ: {extra}",
            "english": f"Do not stop your medicine or double a dose without asking your doctor. Clinician note: {extra}",
        }
        return {
            "grounded": True,
            "intent": intent,
            "answer": templates[target],
            "source_field": "extra_notes",
        }

    return {
        "grounded": False,
        "intent": "out_of_scope",
        "answer": REFUSAL_MESSAGES[target],
        "source_field": "none",
    }