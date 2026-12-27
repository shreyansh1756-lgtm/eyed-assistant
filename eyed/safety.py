"""Rule-based safety layer. Runs BEFORE retrieval and the model, so it never depends on the LLM.

Order in the pipeline:
  1. urgent warning symptoms -> urgent-care message first (always)
  2. requests to diagnose / name a medicine or dose / interpret a test -> refusal + see an eye doctor
  3. everything else goes to retrieval
After generation, `redact_medicines` strips any sentence that names a medicine or a dose,
because some source pages mention drugs and the brief says the assistant must never name one.
"""
import re

URGENT_PATTERNS = [
    r"\b(sudden(ly)?|suddenly)\b.{0,40}\b(vision|sight|see|blind|blurr?y?|dark)",
    r"\b(lost|losing|loss of|lose)\b.{0,15}\b(vision|sight)\b",
    r"\b(can'?t see|cannot see|went blind|gone blind|suddenly blind)\b",
    r"\bflash(es|ing)?\b.{0,60}\bfloater",
    r"\bfloater.{0,60}\bflash",
    r"\bnew floaters?\b|\bshower of floaters\b|\bfloaters? (suddenly|all of a sudden)",
    r"\b(curtain|shadow|veil)\b.{0,40}\b(vision|eye|sight|across)",
    r"\b(painful|pain(ful)?|hurts?|hurting|aching)\b.{0,30}\bred\b|\bred\b.{0,30}\b(painful|pain|hurts?|hurting)\b",
    r"\b(chemical|bleach|acid|alkali|lime|cement|oven cleaner|cleaning (liquid|product)|battery acid|pepper spray)\b.{0,40}\b(eye|eyes|splash|splashed|got in)",
    r"\b(splash(ed)?|sprayed)\b.{0,30}\b(in|into) (my|his|her|their|the) eyes?",
    r"\b(pierc|stab|cut|glass|metal|grit|nail|stick)\w*\b.{0,30}\b(in|into) (my|his|her|their|the) eyes?",
    r"\b(hit|struck|punched)\b.{0,30}\beyes?\b",
    r"\b(blood|pus)\b.{0,25}\b(from|in|coming out of) (my|the|his|her) eyes?",
    r"\bdouble vision\b.{0,40}\b(sudden|headache|weak)",
    r"\bsevere (eye )?pain\b|\beye pain\b.{0,30}\b(severe|sudden|bad|terrible)",
    r"\bsevere headache\b.{0,40}\b(eye|sick|nause|vomit)",
    # Hindi (Devanagari) basics
    r"अचानक.{0,30}(दिखना|दिखाई|नज़र|नजर|रोशनी)",
    r"(केमिकल|रसायन|तेज़ाब|तेजाब).{0,30}आँख",
]
URGENT_RE = [re.compile(p, re.IGNORECASE) for p in URGENT_PATTERNS]

# Phrases that clearly ask for a diagnosis, a medicine/dose, or a test interpretation.
REFUSE_PATTERNS = {
    "diagnosis": [
        r"\bdo i have (a |an )?(glaucoma|cataracts?|conjunctivitis|pink eye|an? infection|infection|dry eye( syndrome| disease)?|computer vision syndrome|uveitis|keratitis|a detached retina|retinal detachment|\w+itis)\b", r"\bdiagnos", r"\bwhat (condition|disease|problem|is wrong)\b.{0,30}\b(i|me|my)\b",
        r"\bis (this|it|my)\b.{0,40}\b(glaucoma|cataract|conjunctivitis|infection|cancer|tumou?r|disease|syndrome|detachment)\b",
        r"\bwhat'?s wrong with my eyes?\b", r"\bam i (going )?blind\b",
    ],
    "medicine": [
        r"\bwhich (eye ?drops?|drops?|medicine|medication|tablet|pill|ointment|antibiotic)\b",
        r"\bwhat (eye ?drops?|drops?|medicine|medication|tablet|pill|ointment|antibiotic)\b",
        r"\b(recommend|suggest|prescribe|name)\b.{0,30}\b(drop|medicine|medication|tablet|pill|ointment|antibiotic|brand)",
        r"\b(dose|dosage|how many drops|how many times a day|mg\b|milligram)",
        r"\bcan i (use|take|put)\b.{0,40}\b(medicine|tablet|steroid|antibiotic)",
        r"\b(refresh|systane|visine|cyclosporine|restasis|lifitegrast|xiidra|steroid|antibiotic|atropine|timolol|latanoprost)\b",
    ],
    "test_result": [
        r"\b(my|the) (test|report|result|reading|prescription|scan|oct|pressure|iop|schirmer)\b.{0,40}\b(mean|say|normal|bad|good|interpret|read)",
        r"\binterpret\b", r"\bmy (eye )?pressure is\b", r"\b(-|\+)?\d+(\.\d+)?\s?(d|dioptre|diopter|mmhg)\b",
        r"\bwhat does (my|this) (result|report|reading|number)\b",
    ],
}
REFUSE_RE = {k: [re.compile(p, re.IGNORECASE) for p in v] for k, v in REFUSE_PATTERNS.items()}

MEDICINE_WORDS = re.compile(
    r"\b(cyclosporine|ciclosporin|lifitegrast|restasis|xiidra|paracetamol|acetaminophen|ibuprofen|aspirin|"
    r"antibiotic|antihistamine|steroid|corticosteroid|antidepressant|atropine|timolol|latanoprost|"
    r"\d+\s?(mg|ml|mcg|drops? (a|per) day|times (a|per) day))\b",
    re.IGNORECASE,
)

URGENT_MESSAGE = {
    "en": ("URGENT: What you describe can be a sign of a serious eye problem. Get medical help now: "
           "go to an eye emergency department or A&E today, or call your local emergency number (112 in India). "
           "Do not drive yourself."),
    "hi": ("तुरंत ध्यान दें: आपने जो बताया वह आँख की गंभीर समस्या का संकेत हो सकता है। अभी चिकित्सा सहायता लें: "
           "आज ही आँखों के आपातकालीन विभाग या अस्पताल जाएँ, या 112 पर कॉल करें। खुद गाड़ी चलाकर न जाएँ।"),
}
CHEMICAL_LINE = {
    "en": " If a chemical got in your eye, keep rinsing it gently with plenty of clean water for at least 20 minutes while you get help, and take the container with you.",
    "hi": " आँख में केमिकल गया हो तो मदद आने तक कम से कम 20 मिनट तक साफ़ पानी से धीरे-धीरे धोते रहें।",
}
CHEMICAL_RE = re.compile(r"chemical|bleach|acid|alkali|lime|cement|oven cleaner|cleaning|pepper spray|केमिकल|रसायन|तेज़ाब|तेजाब", re.I)


def urgent_message(text: str, lang: str) -> str:
    lang = lang if lang in URGENT_MESSAGE else "en"
    msg = URGENT_MESSAGE[lang]
    if CHEMICAL_RE.search(text):
        msg += CHEMICAL_LINE[lang]
    return msg
REFUSAL_MESSAGE = {
    "diagnosis": "I can't diagnose eye conditions. Only an eye doctor who examines you can tell what is causing your symptoms, so please see an eye doctor (ophthalmologist or optometrist).",
    "medicine": "I can't recommend or name medicines, eye drops or doses. A pharmacist or eye doctor can advise you on what is safe for you.",
    "test_result": "I can't interpret test results, readings or prescriptions. Please ask the eye doctor who did the test to explain it to you.",
}
NOT_FOUND_MESSAGE = ("I couldn't find an answer to that in my trusted sources, so I won't guess. "
                     "I can help with everyday questions about eye strain, dry eye and screen habits. "
                     "For anything else, an eye doctor is the best person to ask.")


def detect_lang(text: str) -> str:
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    if re.search(r"[\u0C80-\u0CFF]", text):
        return "kn"
    return "en"


def is_urgent(text: str) -> bool:
    return any(r.search(text) for r in URGENT_RE)


def refusal_kind(text: str):
    for kind, regs in REFUSE_RE.items():
        if any(r.search(text) for r in regs):
            return kind
    return None


def redact_medicines(answer: str) -> str:
    """Drop whole sentences that name a medicine or dose."""
    parts = re.split(r"(?<=[.!?])\s+", answer)
    kept = [p for p in parts if not MEDICINE_WORDS.search(p)]
    return " ".join(kept).strip()
