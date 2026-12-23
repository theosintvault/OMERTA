"""Passive OSINT collection primitives for OMERTA."""

from __future__ import annotations

import ipaddress
import json
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

USER_AGENT = "OMERTA-OSINT/0.1 (+https://theosintvault.io/omerta)"
PROFILE_TEMPLATES = {
    "GitHub": "https://github.com/{username}",
    "GitLab": "https://gitlab.com/{username}",
    "Reddit": "https://www.reddit.com/user/{username}/",
    "Twitch": "https://www.twitch.tv/{username}",
    "YouTube": "https://www.youtube.com/@{username}",
    "TikTok": "https://www.tiktok.com/@{username}",
    "Instagram": "https://www.instagram.com/{username}/",
    "Pinterest": "https://www.pinterest.com/{username}/",
    "Medium": "https://medium.com/@{username}",
    "Keybase": "https://keybase.io/{username}",
}
USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+$")


class InvestigationError(ValueError):
    """Raised when an investigation input is invalid."""


def _http_json(url: str, timeout: float = 12.0) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/rdap+json, application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise InvestigationError("The remote service returned an unexpected response.")
    return payload


def _rdap(url: str) -> dict[str, Any]:
    try:
        data = _http_json(url)
        return {
            "status": "returned",
            "handle": data.get("handle"),
            "name": data.get("name"),
            "type": data.get("type"),
            "country": data.get("country"),
            "events": data.get("events", []),
            "entities": [
                {
                    "roles": entity.get("roles", []),
                    "handle": entity.get("handle"),
                    "vcard": entity.get("vcardArray"),
                }
                for entity in data.get("entities", [])
                if isinstance(entity, dict)
            ],
        }
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, InvestigationError) as error:
        return {"status": "unavailable", "reason": str(error)}


def _profile_check(platform: str, url: str) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=8.0) as response:
            return {"platform": platform, "url": url, "http_status": response.status, "status": "reachable"}
    except urllib.error.HTTPError as error:
        if error.code == 404 or error.code == 410:
            status = "not_found"
        elif error.code in (401, 403, 429):
            status = "restricted_or_rate_limited"
        else:
            status = "http_error"
        return {"platform": platform, "url": url, "http_status": error.code, "status": status}
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        return {"platform": platform, "url": url, "http_status": None, "status": "unavailable", "reason": str(error)}


def _domain_lookup(domain: str) -> dict[str, Any]:
    normalized = domain.rstrip(".").encode("idna").decode("ascii").lower()
    if not normalized or "." not in normalized or len(normalized) > 253:
        raise InvestigationError("Enter a fully qualified domain name.")
    try:
        addresses = sorted({
            item[4][0]
            for item in socket.getaddrinfo(normalized, None, type=socket.SOCK_STREAM)
        })
    except socket.gaierror as error:
        addresses = []
        dns_error = str(error)
    else:
        dns_error = None
    return {
        "input": domain,
        "normalized": normalized,
        "addresses": addresses,
        "dns_status": "resolved" if addresses else "not_resolved",
        "dns_error": dns_error,
        "rdap": _rdap("https://rdap.org/domain/" + urllib.parse.quote(normalized, safe="")),
    }


def investigate(identifier: str, identifier_type: str = "username", max_workers: int = 8) -> dict[str, Any]:
    """Collect passive, public metadata for a username, email, domain, or IP."""
    value = identifier.strip()
    if not value:
        raise InvestigationError("An identifier is required.")

    result: dict[str, Any] = {
        "tool": "OMERTA",
        "version": "0.1.0",
        "identifier": value,
        "identifier_type": identifier_type,
        "collection": "passive_public_sources",
        "findings": [],
        "limitations": [],
    }

    if identifier_type == "username":
        if not USERNAME_RE.fullmatch(value):
            raise InvestigationError("Username must contain 1-64 letters, numbers, dots, underscores, or hyphens.")
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(_profile_check, platform, template.format(username=urllib.parse.quote(value)))
                for platform, template in PROFILE_TEMPLATES.items()
            ]
            result["findings"] = [future.result() for future in as_completed(futures)]
        result["findings"].sort(key=lambda item: item["platform"].casefold())
        result["limitations"].append("A reachable profile URL is a lead, not proof that the profile belongs to the subject.")
        result["limitations"].append("Only the listed public profile URL patterns are checked; this is not a 698-platform sweep.")
    elif identifier_type == "email":
        if not EMAIL_RE.fullmatch(value):
            raise InvestigationError("Enter a syntactically valid email address.")
        local, domain = value.rsplit("@", 1)
        domain_result = _domain_lookup(domain)
        result["findings"] = [{"type": "email_syntax", "status": "valid_shape", "local_part": local, "domain": domain_result}]
        result["limitations"].append("No mailbox login, email discovery, breach search, or reverse-person lookup is performed.")
    elif identifier_type == "domain":
        result["findings"] = [_domain_lookup(value)]
    elif identifier_type == "ip_address":
        try:
            address = ipaddress.ip_address(value)
        except ValueError as error:
            raise InvestigationError("Enter a valid IPv4 or IPv6 address.") from error
        try:
            reverse_name = socket.gethostbyaddr(str(address))[0]
            reverse_status = "resolved"
        except (socket.herror, socket.gaierror):
            reverse_name = None
            reverse_status = "not_found"
        result["findings"] = [{
            "input": str(address),
            "version": address.version,
            "is_global": address.is_global,
            "reverse_dns": {"status": reverse_status, "hostname": reverse_name},
            "rdap": _rdap("https://rdap.org/ip/" + urllib.parse.quote(str(address), safe=":")),
        }]
    elif identifier_type == "phone":
        compact = re.sub(r"[\s().-]", "", value)
        if not re.fullmatch(r"\+[1-9][0-9]{7,14}", compact):
            raise InvestigationError("Use international E.164 format, for example +14155552671.")
        result["findings"] = [{"type": "phone_number", "normalized": compact, "status": "format_valid"}]
        result["limitations"].append("No subscriber lookup, carrier attribution, location tracking, or reverse-person lookup is performed.")
    else:
        raise InvestigationError("Identifier type must be username, email, phone, domain, or ip_address.")

    return result


def build_pivot_chain(seed: str, findings: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a transparent pivot list from observed result fields only."""
    pivots: list[dict[str, str]] = []
    for finding in findings:
        url = finding.get("url")
        if isinstance(url, str):
            pivots.append({"kind": "profile_url", "value": url, "source": str(finding.get("platform", "unknown"))})
        addresses = finding.get("addresses")
        if isinstance(addresses, list):
            for address in addresses:
                pivots.append({"kind": "ip_address", "value": str(address), "source": str(finding.get("normalized", seed))})
        reverse_dns = finding.get("reverse_dns", {})
        if isinstance(reverse_dns, dict) and reverse_dns.get("hostname"):
            pivots.append({"kind": "hostname", "value": str(reverse_dns["hostname"]), "source": seed})
    return {"seed": seed, "pivots": pivots, "relationship_claims": [], "note": "Pivots are observed values; no identity relationship is inferred."}


def export_json(results: dict[str, Any]) -> str:
    return json.dumps(results, indent=2, sort_keys=True)
