"""08-morse-audio-translator.py — Python port of the JavaScript translator.

Text <-> Morse code translator with a visual "timing pulse" strip: dots are
one block, dashes three blocks, intra-character gaps one unit, letter gaps
three units, and word gaps seven units — the standard Morse timing ratios.
Also estimates transmission duration at a given WPM speed.

Run with:  python 20-unique-codes/08-morse-audio-translator.py
Standard library only (``re``, ``sys``).
"""

import re
import sys

MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.", "!": "-.-.--",
    "/": "-..-.", "(": "-.--.", ")": "-.--.-", "&": ".-...", ":": "---...",
    ";": "-.-.-.", "=": "-...-", "+": ".-.-.", "-": "-....-", "_": "..--.-",
    '"': ".-..-.", "$": "...-..-", "@": ".--.-.",
}

REVERSE = {code: ch for ch, code in MORSE.items()}

BLOCK = "▮"
GAP = "·"


def encode_morse(text: str) -> str:
    """Encode plain text to Morse, words separated by `` / ``.

    Args:
        text: Text to encode (case-insensitive).

    Returns:
        Morse code string.

    Raises:
        ValueError: On an unsupported character.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    words = []
    for word in text.upper().split():
        codes = []
        for ch in word:
            if ch not in MORSE:
                raise ValueError(f"no Morse code for character: {ch!r}")
            codes.append(MORSE[ch])
        words.append(" ".join(codes))
    return " / ".join(words)


def decode_morse(morse: str) -> str:
    """Decode Morse (``/`` separates words, spaces separate letters) to text.

    Args:
        morse: Morse string.

    Returns:
        Decoded uppercase text.

    Raises:
        ValueError: On an unknown Morse sequence.
    """
    if not isinstance(morse, str):
        raise TypeError("morse must be a string")
    words = []
    for word in re.split(r"\s*/\s*", morse.strip()):
        if not word:
            continue
        letters = []
        for code in word.split():
            if code not in REVERSE:
                raise ValueError(f"unknown Morse sequence: {code!r}")
            letters.append(REVERSE[code])
        words.append("".join(letters))
    return " ".join(words)


def timing_strip(text: str) -> dict:
    """Build the visual timing-pulse strip for text (one cell per time unit).

    Args:
        text: Text whose timings to visualise.

    Returns:
        ``{"strip": str, "units": int}`` where a dot is 1 unit, a dash 3,
        a letter gap 3, and a word gap 7.
    """
    strip_chars: list[str] = []
    words = text.upper().split()
    for wi, word in enumerate(words):
        if wi > 0:
            strip_chars.append(GAP * 7)  # word gap: 7 units
        for ci, ch in enumerate(word):
            if ci > 0:
                strip_chars.append(GAP * 3)  # letter gap: 3 units
            if ch not in MORSE:
                raise ValueError(f"no Morse code for character: {ch!r}")
            for si, symbol in enumerate(MORSE[ch]):
                if si > 0:
                    strip_chars.append(GAP)  # intra-character gap: 1 unit
                strip_chars.append(BLOCK if symbol == "." else BLOCK * 3)
    strip = "".join(strip_chars)
    return {"strip": strip, "units": len(strip)}


def estimate_duration_ms(text: str, wpm: float = 20) -> float:
    """Estimate transmission duration at a given speed (PARIS standard).

    Args:
        text: Text to time.
        wpm: Speed in words per minute (1 unit = 1200/wpm ms).

    Returns:
        Duration in milliseconds.
    """
    if not wpm > 0:
        raise ValueError("wpm must be positive")
    return timing_strip(text)["units"] * (1200 / wpm)


def main() -> None:
    """Demo entry point, run when executed as a script."""
    sys.stdout.reconfigure(encoding="utf-8")  # block glyphs on Windows consoles
    message = "HELLO WORLD 73"
    morse = encode_morse(message)
    print(f"Text : {message}")
    print(f"Morse: {morse}")
    print(f"Back : {decode_morse(morse)}")
    timing = timing_strip(message)
    print(f"\nTiming strip ({timing['units']} units; "
          "dot=1, dash=3, letter gap=3, word gap=7):")
    print(timing["strip"])
    for wpm in (5, 20, 40):
        print(f"  at {wpm} wpm: {estimate_duration_ms(message, wpm) / 1000:.2f} s")
    print("\nSOS:", encode_morse("SOS"))


if __name__ == "__main__":
    main()
