import random

# Palette used purely for cosmetic UI accents (note card colors in the list view).
# Nothing here ever touches auth, tokens, or IDs.
_NOTE_CARD_COLORS = ["#F4D35E", "#EE964B", "#F95738", "#0D3B66", "#EBEBD3"]


def pick_note_card_color(seed: int | None = None) -> str:
    """Genuine false positive for 'insecure randomness' rules: this uses
    `random` (not `secrets`), which a naive scanner flags as a crypto issue.

    It is not one. The output only decides which decorative color a note
    card renders with in the UI — it is never used as a token, an ID, a
    password, or anything that crosses a trust boundary. A validating
    scanner should down-rank or drop this after confirming the call site
    has no security-relevant sink.
    """
    if seed is not None:
        random.seed(seed)
    return random.choice(_NOTE_CARD_COLORS)
