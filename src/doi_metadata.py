"""Retrieve and map citation metadata for DOI identifiers."""

import html
import re
from urllib.parse import quote

import requests


class DOIError(Exception):
    """Raised when DOI metadata cannot be retrieved or used."""


def _normalize_doi(value):
    """Accept a DOI identifier or a DOI resolver URL."""
    doi = value.strip()
    doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
    if doi.lower().startswith("doi:"):
        doi = doi[4:].strip()
    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi, flags=re.IGNORECASE):
        raise DOIError("Enter a valid DOI identifier.")
    return doi


def _first_value(value):
    """Return a displayable value from common CSL JSON scalar/list fields."""
    if isinstance(value, list):
        value = value[0] if value else ""
    return html.unescape(str(value)).strip() if value is not None else ""


def _author_names(authors):
    """Format CSL author entries for the existing author field."""
    names = []
    for author in authors or []:
        if not isinstance(author, dict):
            continue
        name = author.get("literal") or " ".join(
            part for part in (author.get("given"), author.get("family")) if part
        )
        if name:
            names.append(html.unescape(name).strip())
    all_names = " and ".join(names)
    if len(all_names) > 50 and names:
        return f"{names[0]} et al."
    return all_names


def _publication_year(metadata):
    """Get the first available publication year from CSL date fields."""
    for field in (
        "issued",
        "published",
        "published-print",
        "published-online",
        "created",
    ):
        date = metadata.get(field)
        if not isinstance(date, dict):
            continue
        date_parts = date.get("date-parts")
        if (
            isinstance(date_parts, list)
            and date_parts
            and isinstance(date_parts[0], list)
            and date_parts[0]
        ):
            return str(date_parts[0][0])
    return ""


def _map_metadata(metadata):
    """Convert CSL JSON fields to the application's add-reference form."""
    if not isinstance(metadata, dict):
        raise DOIError("The DOI service returned invalid metadata.")

    title = _first_value(metadata.get("title"))
    if not title:
        raise DOIError("The DOI metadata does not include a title.")

    csl_type = metadata.get("type")
    if csl_type in ("article-journal", "article-magazine", "journal-article"):
        reference_type = "article"
    elif csl_type in ("paper-conference", "proceedings-article"):
        reference_type = "inproceeding"
    else:
        reference_type = "book"

    container_title = _first_value(metadata.get("container-title"))
    volume = _first_value(metadata.get("volume"))
    if not re.fullmatch(r"[1-9]\d*", volume):
        volume = ""

    return {
        "reference_type": reference_type,
        "title": title,
        "author": _author_names(metadata.get("author")),
        "year": _publication_year(metadata),
        "journal": container_title if reference_type == "article" else "",
        "volume": volume if reference_type == "article" else "",
        "pages": _first_value(metadata.get("page"))
        if reference_type in ("article", "inproceeding")
        else "",
        "booktitle": container_title if reference_type == "inproceeding" else "",
    }


def fetch_doi_metadata(value):
    """Fetch DOI metadata using DOI Foundation content negotiation."""
    doi = _normalize_doi(value)
    url = f"https://doi.org/{quote(doi, safe='/')}"
    try:
        response = requests.get(
            url,
            headers={"Accept": "application/vnd.citationstyles.csl+json"},
            timeout=10,
        )
        response.raise_for_status()
        metadata = response.json()
    except (requests.RequestException, ValueError) as error:
        raise DOIError("Could not retrieve metadata for that DOI.") from error

    return _map_metadata(metadata)
