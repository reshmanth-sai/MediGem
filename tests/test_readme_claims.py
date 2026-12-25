"""The README's eye chart and haemoglobin example, checked against the real engine and the recorded run.

If a phrase here starts being caught, that is good news: update the README picture and text with it.
"""

import json
import unittest
from pathlib import Path

from backend.emergency.engine import EmergencyEngine

CAPTURE = Path(__file__).resolve().parents[1] / "frontend_v2/components/landing/data/capture.json"

CAUGHT = ["chest pain", "snake bite", "can't breathe", "swallowed poison", "no chest pain"]
NOT_CAUGHT = [
    "my chest feels heavy", "vomiting blood", "drank bleach", "seene mein dard",
    "child swallowed a battery", "cannot feel my left side",
]


class TestReadmeClaims(unittest.TestCase):
    def test_phrases_behave_as_the_readme_shows(self) -> None:
        engine = EmergencyEngine()
        for phrases, expected in ((CAUGHT, True), (NOT_CAUGHT, False)):
            for phrase in phrases:
                with self.subTest(phrase=phrase):
                    self.assertEqual(engine.evaluate([phrase]).emergency_detected, expected)

    def test_recorded_run_called_normal_haemoglobin_low(self) -> None:
        lab = json.loads(CAPTURE.read_text(encoding="utf-8"))["modalities"]["lab"]
        self.assertIn("Hemoglobin 13.8 13.5 - 17.5 g/dL", lab["input"]["extracted"]["text"])
        self.assertIn("Low Hemoglobin", lab["response"]["risk_flags"])
        self.assertEqual(lab["response"]["status"], "COMPLETED")


if __name__ == "__main__":
    unittest.main()
