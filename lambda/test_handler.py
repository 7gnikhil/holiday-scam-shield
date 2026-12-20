"""Run: python3 test_handler.py  (no AWS needed)."""
from handler import score_message

CASES = [
    ("Dear customer, your parcel is held at customs. Pay Rs 49 clearance fee within 2 hours to release it: bit.ly/parcel-clear", "fraud"),
    ("बधाई हो! आपने ₹10,000 का गिफ्ट कार्ड जीता है। दावा करने के लिए अपना OTP साझा करें।", "fraud"),
    ("మీ బ్యాంక్ ఖాతా బ్లాక్ అవుతుంది. వెంటనే ఈ లింక్‌పై క్లిక్ చేసి మీ వివరాలు నమోదు చేయండి.", "fraud"),
    ("Hi, your train ticket for tomorrow is confirmed. PNR details are in the IRCTC app.", "safe"),
]

for text, expected in CASES:
    r = score_message(text)
    status = "PASS" if r["verdict"] == expected else "FAIL"
    print(f"{status} expected={expected} got={r['verdict']} score={r['risk_score']} lang={r['language']} flags={r['flag_ids']}")
    assert r["verdict"] == expected, r
print("All tests passed.")
