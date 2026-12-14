"""Password generation using the ``secrets`` and ``string`` modules.

``secrets`` is used instead of ``random`` because it is cryptographically
secure, which is essential for generating passwords that resist guessing.
"""

import secrets
import string

# Character sets from the ``string`` module.
LOWERCASE = string.ascii_lowercase   # a-z
UPPERCASE = string.ascii_uppercase   # A-Z
DIGITS = string.digits               # 0-9
PUNCTUATION = string.punctuation     # !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~

# Characters that are easy to confuse (optional to exclude).
AMBIGUOUS = "il1Lo0O"


def build_character_set(use_lower=True, use_upper=True, use_digits=True,
                        use_symbols=True, exclude_ambiguous=False):
    """Build the pool of characters to draw from based on user preferences."""
    pool = ""
    if use_lower:
        pool += LOWERCASE
    if use_upper:
        pool += UPPERCASE
    if use_digits:
        pool += DIGITS
    if use_symbols:
        pool += PUNCTUATION

    if exclude_ambiguous:
        pool = "".join(ch for ch in pool if ch not in AMBIGUOUS)

    return pool


def generate_password(length=16, use_lower=True, use_upper=True, use_digits=True,
                      use_symbols=True, exclude_ambiguous=False):
    """Generate a single strong password.

    Guarantees at least one character from every enabled character set, then
    fills the remaining length with secure random choices and shuffles the
    result so the guaranteed characters are not always at the front.
    """
    pool = build_character_set(use_lower, use_upper, use_digits,
                               use_symbols, exclude_ambiguous)

    if not pool:
        raise ValueError("At least one character set must be enabled.")

    if length < 1:
        raise ValueError("Length must be at least 1.")

    # Determine which sets are enabled so we can guarantee one char from each.
    guaranteed = []
    if use_lower:
        guaranteed.append(secrets.choice(LOWERCASE))
    if use_upper:
        guaranteed.append(secrets.choice(UPPERCASE))
    if use_digits:
        guaranteed.append(secrets.choice(DIGITS))
    if use_symbols:
        guaranteed.append(secrets.choice(PUNCTUATION))

    if exclude_ambiguous:
        guaranteed = [ch for ch in guaranteed if ch not in AMBIGUOUS]

    # Fill the rest of the password with secure random picks from the pool.
    remaining = max(0, length - len(guaranteed))
    random_part = [secrets.choice(pool) for _ in range(remaining)]

    password_chars = guaranteed + random_part

    # Shuffle using a cryptographically secure RNG.
    rng = secrets.SystemRandom()
    rng.shuffle(password_chars)

    return "".join(password_chars)


def generate_passwords(count=1, **kwargs):
    """Generate multiple passwords, returning a list of strings."""
    return [generate_password(**kwargs) for _ in range(count)]


# --------------------------------------------------------------------------- #
# Word-like (pronounceable, meaningless) password generation
# --------------------------------------------------------------------------- #

CONSONANTS = "bcdfghjklmnpqrstvwxyz"
VOWELS = "aeiou"


def _syllable(rng):
    """Build one pronounceable syllable from consonants and vowels."""
    pick = rng.choice
    pattern = pick(["cv", "cvc", "vc", "ccv"])
    syllable = ""
    for token in pattern:
        if token == "c":
            syllable += pick(CONSONANTS)
        else:
            syllable += pick(VOWELS)
    return syllable


def _word(rng, min_syllables=2, max_syllables=3):
    """Build one meaningless word from random syllables."""
    count = rng.randint(min_syllables, max_syllables)
    return "".join(_syllable(rng) for _ in range(count))


def generate_word_password(
    words=3,
    separator="-",
    min_syllables=2,
    max_syllables=3,
    include_digits=True,
    include_symbols=False,
    capitalize=False,
):
    """Generate a password from random, meaningless word-like chunks.

    Example: ``vap-lyn-9-dor``. Easier to read and type than random symbols
    while still providing strong entropy when enough words are used.
    """
    rng = secrets.SystemRandom()
    parts = [_word(rng, min_syllables, max_syllables) for _ in range(words)]

    if capitalize:
        parts = [part.capitalize() for part in parts]

    password = separator.join(parts)

    if include_digits:
        password += separator + str(rng.randint(0, 999))
    if include_symbols:
        password += separator + rng.choice("!@#$%^&*")

    return password
