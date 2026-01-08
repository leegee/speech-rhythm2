#!/usr/bin/env python
"""
English text to rhythm map using CMU Pronouncing Dictionary + punctuation
Outputs a MIDI file representing syllable stress and punctuation pauses 
"""

import nltk
from nltk.corpus import cmudict
import mido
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
                logging.debug(f"No stress in phoneme '{phoneme}' for word '{word}'")
        if not stresses:
            logging.warning(f"No stress extracted for word '{word}'; using fallback 1")
            stresses = [1]
        return stresses
    else:
        logging.info(f"Word not found in CMUdict: '{word}' (using fallback)")
        return [1]


def text_to_rhythm(text):
    """
    Convert text to a rhythm map:
    - words → syllables with stress values
    - punctuation → pause units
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
    return rhythm_map


def rhythm_to_midi(rhythm_map, output_file='rhythm.mid', note=24, bpm=120):
    """
    Convert a rhythm map to a MIDI file.
    - note: MIDI note number (C1 = 24)
    - bpm: tempo
    """
    mid = mido.MidiFile()
    track = mido.MidiTrack()
    mid.tracks.append(track)

    tempo = mido.bpm2tempo(bpm)
    track.append(mido.MetaMessage('set_tempo', tempo=tempo))

    for e in rhythm_map:
        if e['type'] == 'syllable':
            # Map stress to duration (beats) and velocity
            duration = 0.4 if e['stress'] == 1 else 0.2  # stressed = longer
            velocity = 100 if e['stress'] == 1 else 60
            ticks = int(duration * mid.ticks_per_beat)

            # Note on
            track.append(mido.Message('note_on', note=note, velocity=velocity, time=0))
            # Note off
            track.append(mido.Message('note_off', note=note, velocity=velocity, time=ticks))

        elif e['type'] == 'pause':
            # Insert pause by adding ticks without note
            ticks = int(e['value'] * mid.ticks_per_beat)
            track.append(mido.Message('note_off', note=note, velocity=0, time=ticks))

    mid.save(output_file)
    logging.info(f"Saved MIDI file: {output_file}")


if __name__ == "__main__":
    text = "The elephant is a flighty bird, it flts from bough to bough. It makes its nest in a rhubard tree, and whistles like a cow."
    rhythm = text_to_rhythm(text)

    for entry in rhythm:
        print(entry)

    rhythm_to_midi(rhythm)
