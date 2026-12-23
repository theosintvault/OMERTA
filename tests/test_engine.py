from __future__ import annotations

import unittest
from unittest.mock import patch

from omerta.engine import InvestigationError, build_pivot_chain, investigate


class InvestigationTests(unittest.TestCase):
    def test_username_checks_configured_public_profiles(self):
        with patch("omerta.engine._profile_check", side_effect=lambda platform, url: {
            "platform": platform, "url": url, "status": "reachable"
        }):
            result = investigate("sample_user", "username")
        self.assertEqual(result["identifier_type"], "username")
        self.assertEqual(len(result["findings"]), 10)
        self.assertTrue(all(item["status"] == "reachable" for item in result["findings"]))

    def test_username_rejects_invalid_characters(self):
        with self.assertRaises(InvestigationError):
            investigate("bad username", "username")

    def test_domain_returns_dns_and_rdap_metadata(self):
        with patch("omerta.engine.socket.getaddrinfo", return_value=[(2, 1, 6, "", ("203.0.113.10", 0))]), patch(
            "omerta.engine._rdap", return_value={"status": "returned"}
        ):
            result = investigate("example.com", "domain")
        self.assertEqual(result["findings"][0]["addresses"], ["203.0.113.10"])
        self.assertEqual(result["findings"][0]["rdap"]["status"], "returned")

    def test_email_only_validates_shape_and_domain(self):
        with patch("omerta.engine.socket.getaddrinfo", return_value=[]), patch(
            "omerta.engine._rdap", return_value={"status": "unavailable"}
        ):
            result = investigate("analyst@example.com", "email")
        self.assertEqual(result["findings"][0]["status"], "valid_shape")
        self.assertTrue(any("No mailbox login" in item for item in result["limitations"]))

    def test_phone_requires_e164(self):
        result = investigate("+14155552671", "phone")
        self.assertEqual(result["findings"][0]["normalized"], "+14155552671")
        with self.assertRaises(InvestigationError):
            investigate("4155552671", "phone")

    def test_ip_returns_reverse_dns_and_rdap(self):
        with patch("omerta.engine.socket.gethostbyaddr", return_value=("host.example", [], ["8.8.8.8"])), patch(
            "omerta.engine._rdap", return_value={"status": "returned"}
        ):
            result = investigate("8.8.8.8", "ip_address")
        self.assertEqual(result["findings"][0]["reverse_dns"]["hostname"], "host.example")

    def test_pivots_are_observed_not_inferred(self):
        chain = build_pivot_chain("sample", [
            {"platform": "GitHub", "url": "https://github.com/sample", "status": "reachable"},
            {"normalized": "example.com", "addresses": ["203.0.113.10"]},
        ])
        self.assertEqual(len(chain["pivots"]), 2)
        self.assertEqual(chain["relationship_claims"], [])


if __name__ == "__main__":
    unittest.main()
