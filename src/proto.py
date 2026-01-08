#!/usr/bin/env python
"""
English text to rhythm map using CMU Pronouncing Dictionary + punctuation
"""

import nltk
from nltk.corpus import cmudict
import re
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)

nltk.download('cmudict', quiet=True)
cmu = cmudict.dict()

PUNCTUATION_PAUSES = {
    '...': 1.5,
    '…': 1.5,
    '.': 1.2,
    '!': 1.2,
    '?': 1.2,
    ',': 0.5,
    ';': 0.5,
    ':': 0.5,
    '—': 0.8,
}

punct_pattern = '|'.join(re.escape(p) for p in PUNCTUATION_PAUSES.keys())
token_pattern = rf'\w+|{punct_pattern}'


def get_syllable_stress(word):
    """Return a list of stress values for syllables in a word from CMUdict"""
    word_lower = word.lower()
    if word_lower in cmu:
        stresses = []
        for phoneme in cmu[word_lower][0]:
            # Extract stress digits (0,1,2)
            s = re.sub(r'[^0-2]', '', phoneme)
            if s:
                stresses.append(int(s))
            else:
                logging.debug(
                    f"No stress in phoneme '{phoneme}' for word '{word}'"
                )
        if not stresses:
            logging.warning(
                f"No stress extracted for word '{word}'; using fallback 1"
            )
            stresses = [1]
        return stresses
    else:
        logging.info(f"Word not found in CMUdict: '{word}' (using fallback)")
        return [1]


def text_to_rhythm(text):
    """
    Convert text to a rhythm map:
    - words to syllables with stress values
    - punctuation to pause units
    """
    tokens = re.findall(token_pattern, text)
    rhythm_map = []

    for token in tokens:
        if token in PUNCTUATION_PAUSES:
            rhythm_map.append({
                'type': 'pause',
                'value': PUNCTUATION_PAUSES[token],
                'symbol': token
            })
        elif re.match(r'\w+', token):
            stresses = get_syllable_stress(token)
            for i, s in enumerate(stresses):
                rhythm_map.append({
                    'type': 'syllable',
                    'word': token,
                    'index': i,
                    'stress': s
                })
        else:
            # skip unknown
            continue
    return rhythm_map


# Eg
if __name__ == "__main__":
    text = "Hello, world! This is a test..."
    rhythm = text_to_rhythm(text)

    for entry in rhythm:
        print(entry)
