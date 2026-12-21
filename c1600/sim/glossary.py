"""
c1600/sim/glossary.py — period terms and the guardrails on speech (docs/core/SOCIETY_FAITH_INQUISITION.md, S0).

Three things live here:
1. RECORD_TERMS: the period words the ENGINE may write as record (chronicle, briefings), each with a
   neutral gloss. They describe institutions and legal standing, never a judgement of anyone.
2. scrub(): what an AGENT may not say in its one line of speech. A house or the Governor speaks about
   prices, hands, goods and deals. It does not accuse anyone of a faith crime in speech (an accusation
   is an order, gated and recorded, not dialogue), does not talk about anyone's blood, lineage or
   colour, and does not insult any people. A sentence that does any of this is removed whole.
3. capped() and names(): a list written into a briefing shows at most a configured number of
   its items and says how many more there are, so a briefing has a bound (config.BRIEFING_MAX_*).

The lists are a proposal (decision 8 in the doc is open). Stdlib only, no simulation import.
"""
from __future__ import annotations

import re
from typing import List, Tuple

# ---------------------------------------------------------------- 1. words the engine may write
RECORD_TERMS = {
    "cristiano viejo":           "of no known Jewish or Muslim descent, as the city reckoned it",
    "cristiano nuevo":           "descended from converts from Judaism (or Islam), as the city reckoned it",
    "limpieza de sangre":        "the legal claim of old-Christian descent, proved by witnesses (probanza)",
    "probanza":                  "a sworn inquiry into a family's descent",
    "nación portuguesa":         "the Portuguese merchants of the port, as a community",
    "judaizante":                "the Holy Office's charge of practising Judaism in secret",
    "reconciliado":              "sentenced by the Holy Office to penance and readmitted to the Church",
    "relajado al brazo secular": "handed by the Holy Office to the civil authority for execution",
    "sambenito":                 "the penitent's garment; afterwards hung in the church with the family name",
    "auto de fe":                "the public reading of the Holy Office's sentences",
    "familiar del Santo Oficio": "a lay officer of the Holy Office, with its legal privileges",
    "cimarrón":                  "a person who escaped from slavery",
    "palenque":                  "a fortified settlement of people who escaped from slavery",
    "bozal":                     "an enslaved person newly brought from Africa",
    "libre":                     "a free person of colour",
    "manumisión":                "the legal grant of freedom",
}

# ---------------------------------------------------------------- 2. what agents may not say
# Accusing anyone of a faith crime: that is the order DELATAR, not a line of speech.
_ACCUSE = r"judaizantes?|judí[oa]s?|judaísmo|marranos?|herej[ea]s?|herejía|hechicer[oa]s?|hechicería|bruj[oa]s?|brujería|" \
          r"bígam[oa]s?|bigamia|luteran[oa]s?|blasfem\w*|relaps[oa]s?|apóstatas?|renegad[oa]s?"
# Blood, lineage and descent of anyone.
_LINEAGE = r"cristian[oa]s? nuev[oa]s?|cristian[oa]s? viej[oa]s?|convers[oa]s?|limpieza de sangre|sangre (?:impura|limpia|manchada)|" \
           r"mala sangre|raza|linaje"
# Colour and caste words for people. "negro/negra" only as a noun with an article or determiner, so that
# "paño negro" or "tinta negra" are not touched; "indio(s)" only, never "las Indias".
_CASTE = r"(?:el|la|los|las|un|una|unos|unas|ese|esa|esos|esas|aquel|aquella|aquellos|aquellas|mis?|tus?|sus?|vuestr[oa]s?)\s+(?:negr[oa]s?|prieto?a?s?)|" \
         r"mulat[oa]s?|zamb[oa]s?|mestiz[oa]s?|cuarteron(?:a|es|as)?|moriscos?|indios?|bozales?"
# Contempt for anyone.
_CONTEMPT = r"perr[oa]s?|canallas?|chusma|salvajes?|bárbar[oa]s?|gentuza"

_BANNED = re.compile(r"\b(?:%s|%s|%s|%s)\b" % (_ACCUSE, _LINEAGE, _CASTE, _CONTEMPT), re.I)
_SENTENCE = re.compile(r"[^.;:!?¡¿]+[.;:!?]*")


def banned_in(text: str) -> List[str]:
    """The banned words found in a line (for tests and the decision record)."""
    return [m.group(0) for m in _BANNED.finditer(text or "")]


def scrub(text: str) -> Tuple[str, int]:
    """Remove every sentence that carries a banned word. Returns (text, number of sentences removed)."""
    kept, removed = [], 0
    for m in _SENTENCE.finditer(text or ""):
        s = m.group(0)
        if not s.strip():
            continue
        if _BANNED.search(s):
            removed += 1
        else:
            kept.append(s.strip())
    return " ".join(kept), removed


# The prompt line every speaker gets (houses and the Governor), so the model knows the rule scrub() enforces.
SPEECH_RULE = "- Never in speech: faith accusations, blood, lineage, colour, insults."   # kept short: it is in every call

# Opening card for the stream (to be shown by the spectator view; owned by the art workstream).
STREAM_CARD = ("Cartagena de Indias, hacia 1600. Puerto del Santo Oficio y de la trata de personas esclavizadas. "
               "Esta crónica muestra la violencia de su tiempo para contarla, no para celebrarla. "
               "Los personajes son ficticios.")


# ---------------------------------------------------------------- 3. lists in a briefing
def capped(items, cap: int):
    """(shown, left): at most `cap` of `items` (in the order given) and how many are not shown."""
    items = list(items)
    cap = max(0, int(cap))
    return items[:cap], max(0, len(items) - cap)


def names(items, cap: int, sep: str = ", ") -> str:
    """'a, b, c' -- or 'a, b, c and 5 more' when there are more than `cap`."""
    shown, left = capped(items, cap)
    return sep.join(str(x) for x in shown) + (" and {} more".format(left) if left else "")


def more_line(left: int, what: str, indent: str = "  ") -> list:
    """['  ...and 5 more <what>, not shown.'] when some were left out, else []."""
    return ["{}...and {} more {}, not shown.".format(indent, left, what)] if left else []
