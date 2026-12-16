# One project = one video. Narration text per scene; every animation cues on these words.
# Spell numbers and symbols out as they are spoken ("zweiunddreißig", "O von n"), so alignment matches.

STYLE = "brand"        # "brand" (dark, Bioluminescent Night) | "school" (light, school CD) | "plain"
FORMAT = "16:9"        # "16:9" YouTube and beamer | "9:16" Shorts and Reels
LANG = "de"            # narration language for the aligner
NARRATION = "none"     # "elevenlabs" (Voice role) | "own" (Peter's recording) | "none" (silent, silent_len per scene)
VOICE = ""             # voice name for the delivery note, e.g. the ElevenLabs library voice
OUTPUT = "explainer.mp4"
MAX_MB = None          # size cap in MB (e.g. 95 for messengers); None keeps the master quality
SLIDES = "Deck"        # class name in deck/deck.py for make.py slides

SCENES = [
    ("s01_suche", """Stell dir vor, du suchst eine Zahl in einer sortierten Liste."""),
    ("s02_halbieren", """Bei jedem Schritt halbierst du den Suchbereich."""),
]
