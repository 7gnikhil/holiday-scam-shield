"""Holiday Scam Shield - verdict Lambda.

Paste a suspicious Telugu / Hindi / English message, get a verdict,
the red flags that fired, and one safe next step in the same language.

Two layers:
1. Rules layer (always on): urgency, OTP/account asks, shortened links,
   prize/refund/fee bait, account-block threats, KYC and job bait.
2. Model layer (optional): if model.pkl (TF-IDF + logistic regression,
   trained by train_model.py) sits next to this file, its probability
   is blended in. Without it, rules alone decide - honest and demo-safe.
"""

import json
import os
import re

MODEL = None
_model_path = os.path.join(os.path.dirname(__file__), "model.pkl")
if os.path.exists(_model_path):
    try:
        import pickle

        with open(_model_path, "rb") as fh:
            MODEL = pickle.load(fh)
    except Exception:
        MODEL = None


def detect_language(text: str) -> str:
    """Script-range language guess: Telugu, Devanagari (Hindi), else English."""
    for ch in text:
        if "\u0c00" <= ch <= "\u0c7f":
            return "te"
        if "\u0900" <= ch <= "\u097f":
            return "hi"
    return "en"


# (flag id, weight, patterns) - patterns cover en / hi / te phrasings.
RULES = [
    ("otp_ask", 45, [r"\botp\b", r"ओटीपी", r"otp.{0,12}(share|send|tell)", r"साझा करें", r"చెప్పండి"]),
    ("urgency", 20, [r"within \d+\s*(hour|minute)", r"urgent", r"immediately", r"last chance",
                     r"तुरंत", r"जल्दी", r"వెంటనే", r"గంటల్లో"]),
    ("short_link", 25, [r"bit\.ly/", r"tinyurl\.com/", r"t\.co/", r"shorturl", r"rb\.gy/"]),
    ("prize_bait", 30, [r"won|winner|prize|gift card|lottery", r"जीता|बधाई हो|इनाम", r"గెలిచారు|బహుమతి"]),
    ("fee_bait", 30, [r"pay rs\.?\s*\d+", r"clearance fee|processing fee|release fee", r"₹\s*\d+\s*(pay|fee)", r"రుసుము"]),
    ("account_threat", 35, [r"account.{0,20}(block|suspend|freeze|close)", r"खाता.{0,15}(ब्लॉक|बंद)", r"ఖాతా.{0,15}బ్లాక్"]),
    ("kyc_ask", 30, [r"\bkyc\b", r"verify your (account|identity|details)", r"अपना विवरण", r"మీ వివరాలు"]),
    ("delivery_bait", 20, [r"parcel.{0,25}(held|customs|delivery)", r"delivery.{0,15}failed", r"పార్సెల్"]),
    ("job_bait", 20, [r"work from home.{0,25}(earn|salary)", r"part.?time job.{0,25}₹", r"उद्योग|नौकरी.{0,15}₹"]),
    ("link_click", 15, [r"click (here|the link|this link)", r"लिंक पर क्लिक", r"లింక్‌పై క్లిక్", r"https?://"]),
]

FLAG_TEXT = {
    "en": {
        "otp_ask": "Asks for an OTP or secret code",
        "urgency": "Creates urgency so you act without checking",
        "short_link": "Uses a shortened link that hides the real destination",
        "prize_bait": "Promises a prize or gift you never entered for",
        "fee_bait": "Asks for a small fee to release something",
        "account_threat": "Threatens to block your account",
        "kyc_ask": "Asks you to verify identity through a message link",
        "delivery_bait": "Uses a parcel or delivery problem as bait",
        "job_bait": "Promises easy job income",
        "link_click": "Pushes you to click a link",
    },
    "hi": {
        "otp_ask": "OTP या गुप्त कोड मांगता है",
        "urgency": "जल्दी का दबाव बनाता है ताकि आप बिना जांचे कार्रवाई करें",
        "short_link": "छोटा लिंक इस्तेमाल करता है जो असली पता छिपाता है",
        "prize_bait": "ऐसा इनाम या गिफ्ट का वादा करता है जिसके लिए आपने आवेदन नहीं किया",
        "fee_bait": "कुछ जारी करने के लिए छोटी फीस मांगता है",
        "account_threat": "आपका खाता ब्लॉक करने की धमकी देता है",
        "kyc_ask": "मैसेज लिंक से पहचान सत्यापित करने को कहता है",
        "delivery_bait": "पार्सल या डिलीवरी समस्या को लालच बनाता है",
        "job_bait": "आसान नौकरी आय का वादा करता है",
        "link_click": "लिंक पर क्लिक करने का दबाव डालता है",
    },
    "te": {
        "otp_ask": "OTP లేదా రహస్య కోడ్ అడుగుతుంది",
        "urgency": "తనిఖీ చేయకుండా చర్య తీసుకునేలా తొందర ఒత్తిడి సృష్టిస్తుంది",
        "short_link": "అసలు చిరునామాను దాచే చిన్న లింక్ వాడుతుంది",
        "prize_bait": "మీరు దరఖాస్తు చేయని బహుమతి లేదా గిఫ్ట్ వాగ్దానం చేస్తుంది",
        "fee_bait": "ఏదైనా విడుదల చేయడానికి చిన్న రుసుము అడుగుతుంది",
        "account_threat": "మీ ఖాతాను బ్లాక్ చేస్తామని బెదిరిస్తుంది",
        "kyc_ask": "మెసేజ్ లింక్ ద్వారా గుర్తింపు ధృవీకరించమని అడుగుతుంది",
        "delivery_bait": "పార్సెల్ లేదా డెలివరీ సమస్యను ఎరగా వాడుతుంది",
        "job_bait": "సులభమైన ఉద్యోగ ఆదాయాన్ని వాగ్దానం చేస్తుంది",
        "link_click": "లింక్‌పై క్లిక్ చేయమని ఒత్తిడి చేస్తుంది",
    },
}

NEXT_STEP = {
    "en": {
        "fraud": "Do not click or reply. Check directly in the official app, or call the number on your card. If money left your account, call 1930 now.",
        "suspicious": "Do not click yet. Open the official app or website yourself and check there first.",
        "safe": "No strong scam signs found. Still, never share an OTP with anyone.",
    },
    "hi": {
        "fraud": "क्लिक या जवाब न दें। आधिकारिक ऐप में खुद जांचें, या कार्ड पर दिए नंबर पर कॉल करें। पैसे कटे हों तो तुरंत 1930 पर कॉल करें।",
        "suspicious": "अभी क्लिक न करें। आधिकारिक ऐप या वेबसाइट खुद खोलकर पहले वहां जांचें।",
        "safe": "धोखाधड़ी के मजबूत संकेत नहीं मिले। फिर भी, OTP कभी किसी के साथ साझा न करें।",
    },
    "te": {
        "fraud": "క్లిక్ చేయకండి, జవాబు ఇవ్వకండి. అధికారిక యాప్‌లో మీరే తనిఖీ చేయండి, లేదా కార్డుపై ఉన్న నంబర్‌కు కాల్ చేయండి. డబ్బు పోయి ఉంటే వెంటనే 1930కి కాల్ చేయండి.",
        "suspicious": "ఇంకా క్లిక్ చేయకండి. అధికారిక యాప్ లేదా వెబ్‌సైట్ మీరే తెరిచి ముందు అక్కడ తనిఖీ చేయండి.",
        "safe": "మోసం బలమైన సంకేతాలు కనబడలేదు. అయినా, OTP ఎప్పుడూ ఎవరితోనూ పంచుకోకండి.",
    },
}

VERDICT_LABEL = {
    "en": {"fraud": "Likely fraud", "suspicious": "Suspicious - check first", "safe": "Looks safe"},
    "hi": {"fraud": "संभावित धोखाधड़ी", "suspicious": "संदिग्ध - पहले जांचें", "safe": "सुरक्षित लगता है"},
    "te": {"fraud": "మోసం అయ్యే అవకాశం ఎక్కువ", "suspicious": "అనుమానాస్పదం - ముందు తనిఖీ చేయండి", "safe": "సురక్షితంగా ఉంది"},
}


def score_message(text: str) -> dict:
    lang = detect_language(text)
    lowered = text.lower()
    flags, score = [], 0
    for flag_id, weight, patterns in RULES:
        if any(re.search(p, lowered) or re.search(p, text) for p in patterns):
            flags.append(flag_id)
            score += weight

    model_prob = None
    if MODEL is not None:
        try:
            model_prob = float(MODEL.predict_proba([text])[0][1])
            score = int(0.55 * score + 0.45 * model_prob * 100)
        except Exception:
            model_prob = None

    score = max(0, min(100, score))
    verdict = "fraud" if score >= 55 else "suspicious" if score >= 25 else "safe"
    return {
        "verdict": verdict,
        "verdict_label": VERDICT_LABEL[lang][verdict],
        "risk_score": score,
        "language": lang,
        "flags": [FLAG_TEXT[lang][f] for f in flags],
        "flag_ids": flags,
        "next_step": NEXT_STEP[lang][verdict],
        "model_used": model_prob is not None,
    }


def lambda_handler(event, context=None):
    body = event.get("body") or "{}"
    if isinstance(body, str):
        body = json.loads(body or "{}")
    text = (body.get("text") or "").strip()
    if not text:
        return {"statusCode": 400, "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "text is required"})}
    result = score_message(text)
    return {"statusCode": 200,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps(result, ensure_ascii=False)}


if __name__ == "__main__":
    import sys
    print(json.dumps(score_message(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
