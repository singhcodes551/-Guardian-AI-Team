"""Tests for the Incident CSV Export API."""

import csv
import io
import unittest
import uuid
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
))

from fastapi.testclient import TestClient
from app.main import app
from app.services.store import store
from app.models.incident import Incident, IncidentCategory, IncidentStatus

client = TestClient(app)


class TestIncidentExport(unittest.TestCase):

    def setUp(self):
        self.session_id = f"export-test-{uuid.uuid4()}"
        self.original_active_session = store.active_session_id

        now = datetime.utcnow()

        self.incident_high = Incident(
            anomaly_id="anomaly-001",
            session_id=self.session_id,
            category=IncidentCategory.INTRUSION_ATTEMPT,
            severity="HIGH",
            title="Suspicious login attempt",
            description="Multiple failed login attempts detected.",
            root_cause_hypothesis="Possible brute-force attack.",
            potential_impact="Unauthorized access.",
            first_seen=now,
            last_seen=now,
            status=IncidentStatus.RESOLVED,
            affected_ips=["192.168.1.100"],
            remediation_steps=["Block suspicious IP"],
        )

        self.incident_low = Incident(
            anomaly_id="anomaly-002",
            session_id=self.session_id,
            category=IncidentCategory.SYSTEM_CRASH,
            severity="LOW",
            title="System service interruption",
            description="A service stopped unexpectedly.",
            root_cause_hypothesis="Possible service failure.",
            potential_impact="Temporary service disruption.",
            first_seen=now,
            last_seen=now,
            status=IncidentStatus.OPEN,
            affected_ips=["192.168.1.101"],
            remediation_steps=["Restart service"],
        )

        store.incidents[self.session_id] = [
            self.incident_high,
            self.incident_low,
        ]
        store.active_session_id = self.session_id

    def tearDown(self):
        store.incidents.pop(self.session_id, None)
        store.active_session_id = self.original_active_session

    def test_01_export_all_incidents(self):
        response = client.get(
            f"/api/incidents/export?session_id={self.session_id}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.headers["content-type"])
        self.assertIn(
            "attachment",
            response.headers["content-disposition"]
        )

        rows = list(csv.DictReader(io.StringIO(response.text)))

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["Title"], "Suspicious login attempt")
        self.assertEqual(rows[1]["Title"], "System service interruption")

    def test_02_export_with_multiple_filters(self):
        response = client.get(
            f"/api/incidents/export?session_id={self.session_id}"
            "&severity=HIGH&status=resolved"
            "&category=Intrusion%20Attempt"
        )

        self.assertEqual(response.status_code, 200)

        rows = list(csv.DictReader(io.StringIO(response.text)))

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Severity"], "HIGH")
        self.assertEqual(rows[0]["Status"], "resolved")
        self.assertEqual(rows[0]["Category"], "Intrusion Attempt")

    def test_03_export_empty_session(self):
        response = client.get(
            "/api/incidents/export?session_id=nonexistent-session"
        )

        self.assertEqual(response.status_code, 200)

        rows = list(csv.DictReader(io.StringIO(response.text)))
        self.assertEqual(len(rows), 0)

    def test_04_export_preserves_incident_details(self):
        response = client.get(
            f"/api/incidents/export?session_id={self.session_id}"
        )

        rows = list(csv.DictReader(io.StringIO(response.text)))
        first = rows[0]

        self.assertEqual(first["Anomaly ID"], "anomaly-001")
        self.assertEqual(first["Affected IPs"], "192.168.1.100")
        self.assertEqual(
            first["Remediation Steps"],
            "Block suspicious IP"
        )


if __name__ == "__main__":
    unittest.main()