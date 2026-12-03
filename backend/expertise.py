"""Rank faculty by evidence in their academic profiles."""
from difflib import get_close_matches
import re
import unicodedata

ALIASES = {"ai": "artificial intelligence", "ml": "machine learning",
           "nlp": "natural language processing", "archietyre": "architecture"}


def normalize(value):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value or "").casefold()))


def rank(profiles, query, evidence):
    indexed = [(profile, [(label, weight, normalize(value)) for label, weight, value in evidence(profile)])
               for profile in profiles]
    vocabulary = sorted({word for _, fields in indexed for _, _, value in fields for word in value.split()})
    query = " ".join(ALIASES.get(word, word) if word in ALIASES or word in vocabulary or len(word) < 5
                     else next(iter(get_close_matches(word, vocabulary, n=1, cutoff=.84)), word)
                     for word in normalize(query).split())
    words = set(query.split())
    results = []
    for profile, fields in indexed:
        covered, best = set(), (0, "")
        for label, weight, value in fields:
            terms = set(value.split())
            for short, expanded in ALIASES.items():
                if short in terms:
                    terms.update(expanded.split())
            matched = terms & words
            covered.update(matched)
            if matched:
                exact = f" {query} " in f" {value} "
                best = max(best, (weight * (len(matched) + (5 if exact else 0)), label))
        if covered == words:
            results.append((-best[0], profile.full_name.casefold(), profile.id, profile, best[1]))
    return [(profile, match) for _, _, _, profile, match in sorted(results)]
