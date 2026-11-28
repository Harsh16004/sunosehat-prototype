"""Multilingual spoken script builder & transcript helper for SunoSehat.

Runs 100% locally without external API keys. Generates natural, warm,
full-language spoken after-visit guides in Hindi, Bhojpuri, Bengali, Odia, and English.
"""

import re
from datetime import datetime, timedelta

SUPPORTED_LANGUAGES = {
    "hindi": {"label": "हिन्दी (Hindi)", "tts_lang": "hi-IN", "stt_lang": "hi-IN"},
    "bhojpuri": {"label": "भोजपुरी (Bhojpuri)", "tts_lang": "hi-IN", "stt_lang": "hi-IN"},
    "bengali": {"label": "বাংলা (Bengali)", "tts_lang": "bn-IN", "stt_lang": "bn-IN"},
    "odia": {"label": "ଓଡ଼ିଆ (Odia)", "tts_lang": "or-IN", "stt_lang": "or-IN"},
    "english": {"label": "English", "tts_lang": "en-IN", "stt_lang": "en-IN"},
}

MONTHS_LOCALIZED = {
    "hindi": {
        1: "जनवरी", 2: "फ़रवरी", 3: "मार्च", 4: "अप्रैल", 5: "मई", 6: "जून",
        7: "जुलाई", 8: "अगस्त", 9: "सितंबर", 10: "अक्टूबर", 11: "नवंबर", 12: "दिसंबर",
    },
    "bhojpuri": {
        1: "जनवरी", 2: "फ़रवरी", 3: "मार्च", 4: "अप्रैल", 5: "मई", 6: "जून",
        7: "जुलाई", 8: "अगस्त", 9: "सितंबर", 10: "अक्टूबर", 11: "नवंबर", 12: "दिसंबर",
    },
    "bengali": {
        1: "জানুয়ারি", 2: "ফেব্রুয়ারি", 3: "মার্চ", 4: "এপ্রিল", 5: "মে", 6: "জুন",
        7: "জুলাই", 8: "আগস্ট", 9: "সেপ্টেম্বর", 10: "অক্টোবর", 11: "নভেম্বর", 12: "ডিসেম্বর",
    },
    "odia": {
        1: "ଜାନୁଆରୀ", 2: "ଫେବୃଆରୀ", 3: "ମାର୍ଚ୍ଚ", 4: "ଅପ୍ରେଲ", 5: "ମଇ", 6: "ଜୁନ",
        7: "ଜୁଲାଇ", 8: "ଅଗଷ୍ଟ", 9: "ସେପ୍ଟେମ୍ବର", 10: "ଅକ୍ଟୋବର", 11: "ନଭେମ୍ବର", 12: "ଡିସେମ୍ବର",
    },
}

# Phrase-level and term-level offline translations (longest phrases first)
PHRASE_TRANSLATIONS = {
    "hindi": [
        ("Home-cooked roti, rice, dal, green vegetables, and clean drinking water.", "घर की बनी रोटी, चावल, दाल, हरी सब्ज़ियाँ और साफ़ पीने का पानी।"),
        ("Normal home food: roti, rice (chawal), dal, green vegetables, milk, eggs, and plenty of water.", "घर का सादा खाना: रोटी, चावल, दाल, हरी सब्ज़ियाँ, दूध, अंडा और भरपूर पानी।"),
        ("Roti, dal, green vegetables, salads, and small portion of rice with vegetables.", "रोटी, दाल, हरी सब्ज़ियाँ, सलाद और सब्ज़ी के साथ थोड़ा चावल।"),
        ("Alcohol, tobacco, and stopping medicines without asking the doctor.", "शराब, तंबाकू और डॉक्टर से पूछे बिना दवा बंद करना।"),
        ("Alcohol (sharab), tobacco/gutkha, and skipping doses even if you feel better.", "शराब, तंबाकू/गुटखा और तबीयत ठीक लगने पर भी दवा छोड़ना।"),
        ("Sugar, sweets (mithai), sugary tea, fried snacks, and skipping meals after taking morning tablet.", "चीनी, मिठाई, मीठी चाय, तला-भुना खाना और सुबह की गोली के बाद खाना छोड़ना।"),
        ("Sugar, sweets (mithai), sugary drinks, and fried food.", "चीनी, मिठाई, मीठे पेय और तला-भुना खाना।"),
        ("Excess salt, pickles, papad, and packaged salty snacks.", "ज़्यादा नमक, अचार, पापड़ और पैकेट वाला नमकीन।"),
        ("Yellow eyes or dark urine (jaundice), continuous vomiting, or skin rash.", "आँखों का पीला होना या गहरा पीला पेशाब (पीलिया), लगातार उल्टी या त्वचा पर दाने।"),
        ("Yellow eyes (jaundice), continuous vomiting, severe skin rash, or blurred vision.", "आँखों का पीला होना (पीलिया), लगातार उल्टी, त्वचा पर गंभीर दाने या धुंधला दिखना।"),
        ("High fever, continuous vomiting, severe weakness, dizziness, or yellow eyes.", "तेज़ बुखार, लगातार उल्टी, ज़्यादा कमज़ोरी, चक्कर आना या आँखें पीली होना।"),
        ("Sudden dizziness, heavy sweating, shaking hands (low sugar), or foot wounds that do not heal.", "अचानक चक्कर आना, ज़्यादा पसीना आना, हाथ काँपना (कम शुगर) या पैर का घाव न भरना।"),
        ("Sudden dizziness, sweating, trembling hands (low blood sugar), or fainting.", "अचानक चक्कर आना, पसीना आना, हाथ काँपना (कम शुगर) या बेहोशी।"),
        ("Do not stop or double your dose without consulting the clinic.", "क्लीनिक या डॉक्टर से पूछे बिना दवा बंद न करें और न ही दोगुनी खुराक लें।"),
        ("Urine may turn slightly orange-red because of the TB medicine. This is normal and harmless. Do NOT stop medicine on your own.", "टीबी की दवा से पेशाब हल्का नारंगी-लाल हो सकता है। यह सामान्य और सुरक्षित है। अपने आप दवा बंद न करें।"),
        ("Come fasting (empty stomach) for blood sugar test on the next visit.", "अगली मुलाकात पर शुगर की जाँच के लिए खाली पेट आएँ।"),
        ("Morning before food (empty stomach, 30 min before breakfast)", "सुबह खाली पेट (नाश्ते से 30 मिनट पहले)"),
        ("Morning empty stomach (before breakfast)", "सुबह खाली पेट (नाश्ते से पहले)"),
        ("Morning 15 minutes before breakfast", "सुबह नाश्ते से 15 मिनट पहले"),
        ("Morning and Night after food", "सुबह और रात खाने के बाद"),
        ("Morning after breakfast", "सुबह नाश्ते के बाद"),
        ("Night after dinner", "रात के खाने के बाद"),
        ("night (After Lunch)", "रात (खाने के बाद)"),
        ("after lunch", "दोपहर के खाने के बाद"),
        ("after dinner", "रात के खाने के बाद"),
        ("after breakfast", "नाश्ते के बाद"),
        ("before breakfast", "नाश्ते से पहले"),
        ("empty stomach", "खाली पेट"),
        ("after food", "खाने के बाद"),
        ("before food", "खाने से पहले"),
        ("twice daily", "दिन में दो बार"),
        ("once daily", "दिन में एक बार"),
        ("(verify dose)", "(खुराक जाँच लें)"),
        ("General Medicine", "सामान्य चिकित्सा"),
        ("TB & Pulmonology (DOTS)", "टीबी एवं श्वसन विभाग"),
        ("Diabetes & Endocrinology", "मधुमेह विभाग"),
        ("Cardiology / Hypertension", "हृदय एवं रक्तचाप विभाग"),
        ("tablets", "गोलियाँ"),
        ("tablet", "गोली"),
        ("morning", "सुबह"),
        ("afternoon", "दोपहर"),
        ("night", "रात"),
    ],
    "bhojpuri": [
        ("Home-cooked roti, rice, dal, green vegetables, and clean drinking water.", "घर के बनल रोटी, भात, दाल, हरियर सब्ज़ी आ साफ़ पानी।"),
        ("Alcohol, tobacco, and stopping medicines without asking the doctor.", "शराब, तंबाकू आ डॉक्टर से पूछले बिना दवाई बंद कइल।"),
        ("Yellow eyes or dark urine (jaundice), continuous vomiting, or skin rash.", "आँख पीयर होखल, गाढ़ पेशाब (पीलिया), लगातार उल्टी भा देह पर दाना।"),
        ("Do not stop or double your dose without consulting the clinic.", "डॉक्टर से पूछले बिना दवाई बंद मत करीं आ ना दुगना गोली खाईं।"),
        ("Morning empty stomach (before breakfast)", "सुबह खाली पेट (नाश्ता से पहिले)"),
        ("Morning and Night after food", "सुबह आ रात खाना के बाद"),
        ("Night after dinner", "रात के खाना के बाद"),
        ("after lunch", "दुपहर के खाना के बाद"),
        ("empty stomach", "खाली पेट"),
        ("(verify dose)", "(खुराक देख लीं)"),
        ("tablets", "गोली"),
        ("tablet", "गोली"),
        ("morning", "सुबह"),
        ("night", "रात"),
    ],
    "bengali": [
        ("Home-cooked roti, rice, dal, green vegetables, and clean drinking water.", "বাড়ির তৈরি রুটি, ভাত, ডাল, সবুজ শাকসবজি এবং পরিষ্কার জল।"),
        ("Alcohol, tobacco, and stopping medicines without asking the doctor.", "মদ, তামাক এবং ডাক্তারকে না জানিয়ে ওষুধ বন্ধ করা।"),
        ("Yellow eyes or dark urine (jaundice), continuous vomiting, or skin rash.", "চোখ হলুদ হওয়া (জন্ডিস), ক্রমাগত বমি বা ত্বকে র‍্যাশ।"),
        ("Do not stop or double your dose without consulting the clinic.", "ডাক্তারকে না জিজ্ঞাসা করে ওষুধ বন্ধ করবেন না বা ডবল ডোজ খাবেন না।"),
        ("Morning empty stomach (before breakfast)", "সকালে খালি পেটে (নাস্তার আগে)"),
        ("Morning and Night after food", "সকালে ও রাতে খাওয়ার পর"),
        ("Night after dinner", "রাতে খাওয়ার পর"),
        ("(verify dose)", "(ডোজ যাচাই করুন)"),
        ("tablets", "ট্যাবলেট"),
        ("tablet", "ট্যাবলেট"),
    ],
    "odia": [
        ("Home-cooked roti, rice, dal, green vegetables, and clean drinking water.", "ଘର ତିଆରି ରୁଟି, ଭାତ, ଡାଲି, ସବୁଜ ପନିପରିବା ଏବଂ ସଫା ପାଣି।"),
        ("Alcohol, tobacco, and stopping medicines without asking the doctor.", "ମଦ, ତମାଖୁ ଏବଂ ଡାକ୍ତରଙ୍କୁ ନ ପଚାରି ଔଷଧ ବନ୍ଦ କରିବା।"),
        ("Yellow eyes or dark urine (jaundice), continuous vomiting, or skin rash.", "ଆଖି ହଳଦିଆ ହେବା (କାମଳ), ଲଗାତାର ବାନ୍ତି କିମ୍ବା ଚର୍ମରେ ଦାଗ।"),
        ("Do not stop or double your dose without consulting the clinic.", "ଡାକ୍ତରଙ୍କୁ ନ ପଚାରି ଔଷଧ ବନ୍ଦ କରନ୍ତୁ ନାହିଁ କିମ୍ବା ଦୁଇଗୁଣ ଡୋଜ୍ ଖାଆନ୍ତୁ ନାହିଁ।"),
        ("Morning empty stomach (before breakfast)", "ସକାଳେ ଖାଲି ପେଟରେ (ଜଳଖିଆ ପୂର୍ବରୁ)"),
        ("Morning and Night after food", "ସକାଳେ ଓ ରାତିରେ ଖାଇବା ପରେ"),
        ("Night after dinner", "ରାତିରେ ଖାଇବା ପରେ"),
        ("(verify dose)", "(ଡୋଜ୍ ଯାଞ୍ଚ କରନ୍ତୁ)"),
        ("tablets", "ବଟିକା"),
        ("tablet", "ବଟିକା"),
    ],
}


def _localize_text(text: str, target: str) -> str:
    """Translate known English clinical phrases/terms into the target family language."""
    if not text or target == "english":
        return text
    result = text
    for eng, loc in PHRASE_TRANSLATIONS.get(target, []):
        result = re.sub(re.escape(eng), loc, result, flags=re.IGNORECASE)
    return result


def _format_date_human(date_str: str, target: str = "english") -> str:
    if not date_str:
        return "दर्ज नहीं" if target in ("hindi", "bhojpuri") else "not specified"
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        if target in MONTHS_LOCALIZED:
            month_name = MONTHS_LOCALIZED[target][dt.month]
            return f"{dt.day} {month_name} {dt.year}"
        return dt.strftime("%d %B %Y")
    except ValueError:
        return date_str


def build_spoken_guide(visit: dict, lang: str | None = None) -> dict:
    """Build structured spoken sections in the requested family language."""
    target = (lang or visit.get("language") or "hindi").lower()
    if target not in SUPPORTED_LANGUAGES:
        target = "hindi"

    patient = visit.get("patient_name", "Patient")
    doctor = visit.get("doctor_name", "Doctor")
    dept = _localize_text(visit.get("department", "Clinic"), target)
    meds = visit.get("medicines", [])
    avoid = _localize_text(visit.get("diet_avoid", ""), target)
    allowed = _localize_text(visit.get("diet_allowed", ""), target)
    warnings = _localize_text(visit.get("warning_signs", ""), target)
    next_date = _format_date_human(visit.get("next_visit_date", ""), target)
    extra = _localize_text(visit.get("extra_notes", ""), target)

    def fmt_meds(sep: str = "।") -> list[str]:
        return [
            f"{i+1}. {m['name']} — {_localize_text(m['dose'], target)}, {_localize_text(m['timing'], target)}{sep}"
            for i, m in enumerate(meds)
        ]

    if target == "bhojpuri":
        med_lines = fmt_meds("।")
        sections = [
            {
                "key": "intro",
                "title": "नमस्कार / परिचय",
                "text": f"नमस्कार {patient} जी आ परिवार। ई {doctor} ({dept}) के पक्का कइल गइल दवाई के संदेश बा। आराम से सुनीं।",
            },
            {
                "key": "medicines",
                "title": "दवाई कब आ कइसे लेवे के बा",
                "text": "दवाई के नियम: " + (" ".join(med_lines) if med_lines else "कवनो दवाई दर्ज नइखे।"),
            },
            {
                "key": "diet",
                "title": "खाना-पीना आ परहेज",
                "text": f"का खा सकत बानी: {allowed} का ना खाए के बा: {avoid}",
            },
            {
                "key": "warnings",
                "title": "खतरा के निशानी (तुरंत अस्पताल जाईं)",
                "text": f"अगर ई लक्षण दिखे त देर मत करीं आ तुरंत अस्पताल जाईं: {warnings}",
            },
            {
                "key": "followup",
                "title": "अगिला जाँच के तारीख",
                "text": f"अगिला बेर डॉक्टर के देखावे के तारीख बा: {next_date}। {extra}",
            },
        ]
    elif target == "hindi":
        med_lines = fmt_meds("।")
        sections = [
            {
                "key": "intro",
                "title": "परिचय",
                "text": f"नमस्ते {patient} जी और परिवार। यह {doctor} ({dept}) द्वारा सत्यापित दवा का संदेश है। कृपया ध्यान से सुनें।",
            },
            {
                "key": "medicines",
                "title": "दवाइयाँ और समय",
                "text": "आपकी दवाइयाँ: " + (" ".join(med_lines) if med_lines else "कोई दवा दर्ज नहीं है।"),
            },
            {
                "key": "diet",
                "title": "खान-पान और परहेज",
                "text": f"क्या खा सकते हैं: {allowed} क्या नहीं करना है: {avoid}",
            },
            {
                "key": "warnings",
                "title": "खतरे के लक्षण",
                "text": f"अगर इनमें से कोई भी लक्षण दिखे तो तुरंत अस्पताल जाएँ: {warnings}",
            },
            {
                "key": "followup",
                "title": "अगली मुलाकात",
                "text": f"आपकी अगली जाँच की तारीख है {next_date}। {extra}",
            },
        ]
    elif target == "bengali":
        med_lines = fmt_meds("।")
        sections = [
            {
                "key": "intro",
                "title": "পরিচিতি",
                "text": f"নমস্কার {patient} এবং পরিবার। এটি {doctor} ({dept}) দ্বারা নিশ্চিত করা চিকিৎসার ভয়েস গাইড। মন দিয়ে শুনুন।",
            },
            {
                "key": "medicines",
                "title": "ওষুধ ও খাওয়ার সময়",
                "text": "ওষুধের নিয়ম: " + (" ".join(med_lines) if med_lines else "কোনো ওষুধ লেখা নেই।"),
            },
            {
                "key": "diet",
                "title": "খাবার ও সতর্কতা",
                "text": f"যা খেতে পারবেন: {allowed} যা এড়িয়ে চলবেন: {avoid}",
            },
            {
                "key": "warnings",
                "title": "বিপদের লক্ষণ",
                "text": f"এই লক্ষণগুলো দেখলে দেরি না করে হাসপাতালে যান: {warnings}",
            },
            {
                "key": "followup",
                "title": "পরবর্তী ভিজিট",
                "text": f"পরবর্তী ডাক্তার দেখানোর তারিখ: {next_date}। {extra}",
            },
        ]
    elif target == "odia":
        med_lines = fmt_meds("।")
        sections = [
            {
                "key": "intro",
                "title": "ପରିଚୟ",
                "text": f"ନମସ୍କାର {patient} ଏବଂ ପରିବାର। ଏହା {doctor} ({dept}) ଙ୍କ ଦ୍ୱାରା ନିଶ୍ଚିତ ହୋଇଥିବା ଔଷଧ ନିର୍ଦ୍ଦେଶ। ଦୟାକରି ଧ୍ୟାନ ଦେଇ ଶୁଣନ୍ତୁ।",
            },
            {
                "key": "medicines",
                "title": "ଔଷଧ ଏବଂ ସମୟ",
                "text": "ଔଷଧ ନିୟମ: " + (" ".join(med_lines) if med_lines else "କୌଣସି ଔଷଧ ଲେଖା ନାହିଁ।"),
            },
            {
                "key": "diet",
                "title": "ଖାଦ୍ୟ ଏବଂ ସତର୍କତା",
                "text": f"କଣ ଖାଇପାରିବେ: {allowed} କଣ ବର୍ଜନ କରିବେ: {avoid}",
            },
            {
                "key": "warnings",
                "title": "ବିପଦର ଲକ୍ଷଣ",
                "text": f"ଏହି ଲକ୍ଷଣ ଦେଖାଗଲେ ତୁରନ୍ତ ଡାକ୍ତରଖାନା ଯାଆନ୍ତୁ: {warnings}",
            },
            {
                "key": "followup",
                "title": "ପରବର୍ତ୍ତୀ ସାକ୍ଷାତ",
                "text": f"ପରବର୍ତ୍ତୀ ଡାକ୍ତର ଦେଖାଇବା ତାରିଖ: {next_date}। {extra}",
            },
        ]
    else:
        med_lines = fmt_meds(".")
        sections = [
            {
                "key": "intro",
                "title": "Introduction",
                "text": f"Hello {patient} and family. This is your clinician-confirmed care guide from {doctor} at {dept}.",
            },
            {
                "key": "medicines",
                "title": "Medicines & Timings",
                "text": "Your medicines: " + (" ".join(med_lines) if med_lines else "No medicines listed."),
            },
            {
                "key": "diet",
                "title": "Food & What to Avoid",
                "text": f"You can eat: {allowed} Please avoid: {avoid}",
            },
            {
                "key": "warnings",
                "title": "Warning Signs",
                "text": f"Go to the hospital immediately if you notice: {warnings}",
            },
            {
                "key": "followup",
                "title": "Next Visit",
                "text": f"Your next follow-up date is {next_date}. {extra}",
            },
        ]

    full_script = " ".join(s["text"] for s in sections)
    meta = SUPPORTED_LANGUAGES[target]
    localized_meds = [
        {
            "name": m["name"],  # Keep original name so dose-check DB matching stays exact
            "dose": _localize_text(m.get("dose", ""), target),
            "timing": _localize_text(m.get("timing", ""), target),
            "slots": m.get("slots", ["morning"]),
        }
        for m in meds
    ]

    full_script = " ".join(s["text"] for s in sections)
    meta = SUPPORTED_LANGUAGES[target]
    return {
        "language": target,
        "label": meta["label"],
        "tts_lang": meta["tts_lang"],
        "stt_lang": meta["stt_lang"],
        "sections": sections,
        "full_script": full_script,
        "localized": {
            "medicines": localized_meds,
            "warning_signs": warnings,
            "next_visit_date": next_date,
            "extra_notes": extra,
        },
    }
def parse_doctor_transcript(transcript: str) -> dict:
    """Lightweight deterministic parser to pre-fill clinician confirmation form from speech."""
    text = (transcript or "").strip()
    lower = text.lower()

    medicines = []
    med_patterns = [
        r"(4-fdc[\w\s\-]*?(?:tablet|goli)?)",
        r"(metformin\s*\d*\s*mg?)",
        r"(glimepiride\s*\d*\s*mg?)",
        r"(pyridoxine(?:\s*\d*\s*mg?)?)",
        r"(amlodipine\s*\d*\s*mg?)",
        r"(atorvastatin\s*\d*\s*mg?)",
        r"(pantoprazole\s*\d*\s*mg?)",
        r"(ondansetron\s*\d*\s*mg?)",
        r"(azithromycin\s*\d*\s*mg?)",
    ]
    seen = set()
    for pat in med_patterns:
        for match in re.findall(pat, lower):
            name = match.strip().title()
            if name not in seen:
                seen.add(name)
                timing = "Morning and Night after food"
                slots = ["morning", "night"]
                if "khali pet" in lower or "empty stomach" in lower or "before breakfast" in lower:
                    timing = "Morning empty stomach (before breakfast)"
                    slots = ["morning"]
                elif "raat" in lower or "night" in lower:
                    timing = "Night after dinner"
                    slots = ["night"]
                medicines.append(
                    {
                        "name": name,
                        "dose": "1 tablet (verify dose)",
                        "timing": timing,
                        "slots": slots,
                        "duration": "As advised by doctor",
                    }
                )

    if not medicines and text:
        medicines.append(
            {
                "name": "Prescribed Medicine (review name)",
                "dose": "1 tablet",
                "timing": "Morning after breakfast",
                "slots": ["morning"],
                "duration": "Until next visit",
            }
        )

    days_match = re.search(r"(\d+)\s*(?:din|day|days|hafte|week)", lower)
    follow_days = 14
    if days_match:
        val = int(days_match.group(1))
        if "hafte" in lower or "week" in lower:
            follow_days = val * 7
        else:
            follow_days = val
    next_visit = (datetime.now() + timedelta(days=follow_days)).strftime("%Y-%m-%d")

    diet_avoid = "Alcohol, tobacco, and stopping medicines without asking the doctor."
    if "meetha" in lower or "sugar" in lower or "cheeni" in lower:
        diet_avoid = "Sugar, sweets (mithai), sugary drinks, and fried food."
    elif "namak" in lower or "salt" in lower:
        diet_avoid = "Excess salt, pickles, papad, and packaged salty snacks."

    diet_allowed = "Home-cooked roti, rice, dal, green vegetables, and clean drinking water."
    warning_signs = "High fever, continuous vomiting, severe weakness, dizziness, or yellow eyes."
    if "peela" in lower or "jaundice" in lower:
        warning_signs = "Yellow eyes or dark urine (jaundice), continuous vomiting, or skin rash."
    elif "chakkar" in lower or "paseena" in lower:
        warning_signs = "Sudden dizziness, sweating, trembling hands (low blood sugar), or fainting."

    return {
        "medicines": medicines,
        "diet_avoid": diet_avoid,
        "diet_allowed": diet_allowed,
        "warning_signs": warning_signs,
        "next_visit_date": next_visit,
        "extra_notes": "Do not stop or double your dose without consulting the clinic.",
    }