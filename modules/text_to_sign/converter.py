"""
Text-to-Sign Converter
Maps words/letters to ASL sign image/video paths and returns ordered sign sequences.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# ── ASL Sign Dictionary ───────────────────────────────────────────────────────
# Maps lowercase words → sign asset filename (relative to frontend/signs/).
# In production, populate this dict with actual image/gif/video filenames.

WORD_DICTIONARY: dict[str, str] = {
    # Common phrases
    "hello": "hello.gif",
    "hi": "hello.gif",
    "goodbye": "goodbye.gif",
    "bye": "goodbye.gif",
    "yes": "yes.gif",
    "no": "no.gif",
    "please": "please.gif",
    "thank": "thank_you.gif",
    "thanks": "thank_you.gif",
    "thank you": "thank_you.gif",
    "sorry": "sorry.gif",
    "help": "help.gif",
    "water": "water.gif",
    "food": "food.gif",
    "home": "home.gif",
    "school": "school.gif",
    "work": "work.gif",
    "love": "love.gif",
    "family": "family.gif",
    "friend": "friend.gif",
    "name": "name.gif",
    "how are you": "how_are_you.gif",
    "i am fine": "i_am_fine.gif",
    "good": "good.gif",
    "bad": "bad.gif",
    "morning": "morning.gif",
    "night": "night.gif",
    "eat": "eat.gif",
    "drink": "drink.gif",
    "stop": "stop.gif",
    "go": "go.gif",
    "come": "come.gif",
    "need": "need.gif",
    "want": "want.gif",
    "understand": "understand.gif",
    "repeat": "repeat.gif",
    "slow": "slow.gif",
    "where": "where.gif",
    "what": "what.gif",
    "who": "who.gif",
    "when": "when.gif",
    "why": "why.gif",
    "bathroom": "bathroom.gif",
    "hospital": "hospital.gif",
    "doctor": "doctor.gif",
    "emergency": "emergency.gif",
    # Numbers
    **{str(i): f"number_{i}.gif" for i in range(11)},
}

# Alphabet fallback (A–Z)
ALPHABET: dict[str, str] = {ch: f"letter_{ch}.gif" for ch in "abcdefghijklmnopqrstuvwxyz"}


class TextToSignConverter:
    """
    Converts a text string into an ordered list of sign items.

    Each item in the returned list is a dict:
        {
            "token":    str,       # the word or letter that was matched
            "type":     "word" | "letter" | "unknown",
            "sign":     str,       # frontend/signs/<sign> filename, or ""
            "path":     str,       # full relative path for <img> src
        }
    """

    SIGNS_DIR = "frontend/signs"

    def convert(self, text: str) -> list[dict]:
        """Convert text to an ordered list of sign descriptors."""
        text = text.strip().lower()
        tokens = self._tokenize(text)
        results = []
        i = 0
        while i < len(tokens):
            # Try multi-word match (up to 4 words)
            matched = False
            for length in range(min(4, len(tokens) - i), 0, -1):
                phrase = " ".join(tokens[i: i + length])
                if phrase in WORD_DICTIONARY:
                    sign = WORD_DICTIONARY[phrase]
                    results.append(self._make_item(phrase, "word", sign))
                    i += length
                    matched = True
                    break
            if not matched:
                token = tokens[i]
                if token in ALPHABET:
                    sign = ALPHABET[token]
                    results.append(self._make_item(token, "letter", sign))
                else:
                    results.append(self._make_item(token, "unknown", ""))
                i += 1
        return results

    # ── Helpers ────────────────────────────────────────────────────────────

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """Split text into lowercase word tokens, stripping punctuation."""
        return re.findall(r"[a-z0-9]+", text.lower())

    @staticmethod
    def _make_item(token: str, kind: str, sign: str) -> dict:
        return {
            "token": token,
            "type": kind,
            "sign": sign,
            "path": f"signs/{sign}" if sign else "",
        }

    def get_available_words(self) -> list[str]:
        """Return sorted list of all words in the dictionary."""
        return sorted(WORD_DICTIONARY.keys()) + sorted(ALPHABET.keys())


# ── CLI demo ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    converter = TextToSignConverter()
    sample = input("Enter text to convert to signs: ")
    signs = converter.convert(sample)
    print(f"\nSign sequence for '{sample}':")
    for item in signs:
        print(f"  [{item['type']:7}] {item['token']!r:20} → {item['sign'] or '(no sign)'}")
