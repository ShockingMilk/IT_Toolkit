import json
import re
import unittest

from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_ROOT = PROJECT_ROOT / "config" / "schemas"

SESSION_SCHEMA = SCHEMA_ROOT / "session.schema.json"
RESULT_SCHEMA = SCHEMA_ROOT / "result.schema.json"


def load_schema(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def valid_session_example():
    return {
        "contract_version": "1.0.0",
        "session_id": "test-session-001",
        "environment": {
            "platform": "linux_live",
            "version": "0.1.0"
        },
        "paths": {
            "toolkit_root": "/shared/toolkit/application",
            "configuration_root": "/shared/toolkit/configuration",
            "session_root": "/shared/sessions/test-session-001",
            "report_root": "/shared/reports"
        },
        "execution": {
            "mode": "diagnostic",
            "allow_system_changes": False
        }
    }


def valid_result_example():
    return {
        "contract_version": "1.0.0",
        "session_id": "test-session-001",
        "status": "completed",
        "exit_code": 0,
        "started_at": "2026-11-26T14:00:00Z",
        "completed_at": "2026-11-26T14:05:00Z",
        "reports": [
            {
                "type": "json",
                "path": "/shared/reports/test.json"
            }
        ],
        "message": "Diagnostics completed."
    }


class ContractSchemaTests(unittest.TestCase):

    def test_session_schema_is_valid_json(self):
        schema = load_schema(SESSION_SCHEMA)

        self.assertEqual(schema["type"], "object")
        self.assertIn("contract_version", schema["required"])

    def test_result_schema_is_valid_json(self):
        schema = load_schema(RESULT_SCHEMA)

        self.assertEqual(schema["type"], "object")
        self.assertIn("exit_code", schema["required"])

    def test_session_example_contains_required_fields(self):
        schema = load_schema(SESSION_SCHEMA)
        example = valid_session_example()

        for field in schema["required"]:
            self.assertIn(field, example)

    def test_result_example_contains_required_fields(self):
        schema = load_schema(RESULT_SCHEMA)
        example = valid_result_example()

        for field in schema["required"]:
            self.assertIn(field, example)

    def test_session_example_uses_supported_platform(self):
        example = valid_session_example()

        self.assertIn(
            example["environment"]["platform"],
            ("linux_live", "windows_pe"),
        )

    def test_session_example_disallows_system_changes(self):
        example = valid_session_example()

        self.assertFalse(
            example["execution"]["allow_system_changes"]
        )

    def test_session_identifier_is_safe(self):
        example = valid_session_example()
        session_id = example["session_id"]

        self.assertRegex(
            session_id,
            re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$"),
        )

    def test_result_status_matches_exit_code(self):
        example = valid_result_example()

        self.assertEqual(
            example["status"],
            "completed",
        )
        self.assertEqual(
            example["exit_code"],
            0,
        )

    def test_result_timestamps_are_parseable(self):
        example = valid_result_example()

        for field in ("started_at", "completed_at"):
            value = example[field].replace("Z", "+00:00")
            datetime.fromisoformat(value)

    def test_result_reports_have_required_fields(self):
        example = valid_result_example()

        for report in example["reports"]:
            self.assertIn("type", report)
            self.assertIn("path", report)


if __name__ == "__main__":
    unittest.main()
