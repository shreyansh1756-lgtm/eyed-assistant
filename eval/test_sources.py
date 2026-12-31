"""Checks that an LLM answer credits every page it used, whatever citation marks the model leaves.

Run:  python -m eval.test_sources        (no key needed: the model's replies are fixed text)
"""
import sys

from eyed.assistant import EyeDAssistant
from eyed.llm import LLM

GAMING = "My eyes burn after gaming for hours, what can I do?"
# Real reply seen on 1 Jan 2027: advice from the AAO page, but only Cleveland Clinic was credited.
GAMING_REPLY = (
    "Burning eyes after long gaming sessions are a common sign of eye strain and dry eyes. Try the 20-20-20 rule: every "
    "20 minutes look at something 20 ft away for 20 s, keep the screen about 25 inches away and slightly below eye level, "
    "and use a matte filter or adjust brightness to match room lighting. Keep your eyes moist with artificial tears or a "
    "humidifier, and take a break from screens an hour or two before bed to reduce blue light exposure.")
LIDS = "How do I clean my eyelids for dry eyes?"
LIDS_REPLY = ("Put a warm, damp cloth over your eyes for a few minutes to loosen the oil in the glands. Then gently massage "
              "your eyelids and wipe away crusts with cotton wool.")
AAO, CLEVELAND, NHS = "aao-screen-time", "cleveland-eye-strain", "nhs-dry-eyes"
# (name, question, model reply, pages that must be credited, pages that must not be)
CASES = [
    ("no marks", GAMING, GAMING_REPLY, {AAO}, set()),
    ("one mark, wrong page", GAMING, GAMING_REPLY + " [1]", {AAO}, set()),
    ("one page only", LIDS, LIDS_REPLY, {NHS}, {AAO, CLEVELAND}),
    ("wide brackets", LIDS, LIDS_REPLY + " 【1】", {NHS}, {AAO, CLEVELAND}),
    ("Hindi answer, page 2 marked", GAMING, "हर 20 मिनट में ब्रेक लें। [2]", {AAO}, {CLEVELAND}),
    ("list in brackets", LIDS, LIDS_REPLY + " [1, 2]", {NHS}, set()),
]


class FixedLLM(LLM):
    def __init__(self, reply):
        super().__init__(api_key="fixed")
        self.reply = reply

    def chat(self, messages, **kwargs):
        return "NOT_URGENT" if "safety check" in messages[0]["content"] else self.reply


def main():
    bot, failed = EyeDAssistant(), 0
    for name, question, reply, must, must_not in CASES:
        bot.llm = FixedLLM(reply)
        out = bot.answer(question, name)
        got = {s["id"] for s in out["sources"]}
        ok = must <= got and not (must_not & got) and "【" not in out["answer"] and "[" not in out["answer"]
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: credited {sorted(got)}")
    print(f"sources: {len(CASES) - failed}/{len(CASES)}")
    return failed


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
