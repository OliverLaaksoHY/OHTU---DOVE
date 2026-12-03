"""Convert references into BibTeX entries."""

import re

_BIBTEX_SPECIAL_CHARACTERS = {
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "\\": r"\textbackslash{}",
}

def remove_bibtex(value):
    """Remove characters that have BibiTex meaning."""
    clean_string = ""
    for char in str(value):
        clean_string = clean_string + _BIBTEX_SPECIAL_CHARACTERS.get(char, char)
    return clean_string


def citation_key(reference):
    """Build a citation key from the author surname and year."""
    author = reference.author.strip()


    words = author.split()
    surname = words[-1]
    if "," in author:
        surname = author.split(",")[0]

    # removes all things that match \W+ which limits the string to only numbers
    surname = re.sub(r"\W+", "", surname).lower() or "reference"

    return f"{surname}{reference.year}"


def _book_entry(reference, key):
    """Format a book reference as a BibTeX entry."""
    return (
        f"@book{{{key},\n"
        f"  title = {{{remove_bibtex(reference.title)}}},\n"
        f"  author = {{{remove_bibtex(reference.author)}}},\n"
        f"  year = {{{reference.year}}}\n"
        "}\n"
    )


def _article_entry(reference, key):
    """Format an article reference as a BibTeX entry."""
    return (
        f"@article{{{key},\n"
        f"  title = {{{remove_bibtex(reference.title)}}},\n"
        f"  author = {{{remove_bibtex(reference.author)}}},\n"
        f"  journal = {{{remove_bibtex(reference.journal)}}},\n"
        f"  year = {{{reference.year}}},\n"
        f"  volume = {{{reference.volume}}},\n"
        f"  pages = {{{remove_bibtex(reference.pages)}}}\n"
        "}\n"
    )


def _inproceeding_entry(reference, key):
    """Format an inproceedings reference as a BibTeX entry."""
    lines = [
        f"@inproceedings{{{key},",
        f"  title = {{{remove_bibtex(reference.title)}}},",
        f"  author = {{{remove_bibtex(reference.author)}}},",
        f"  booktitle = {{{remove_bibtex(reference.booktitle)}}},",
    ]
    if reference.pages:
        lines.append(f"  pages = {{{remove_bibtex(reference.pages)}}},")
    lines.append(f"  year = {{{reference.year}}}")
    lines.append("}")
    return "\n".join(lines) + "\n"


def to_bibtex(reference):
    """Format a reference as the appropriate BibTeX entry."""
    reference_type = getattr(reference, "reference_type", "book")
    key = citation_key(reference)
    if reference_type == "article":
        return _article_entry(reference, key)
    if reference_type == "inproceeding":
        return _inproceeding_entry(reference, key)
    return _book_entry(reference, key)
