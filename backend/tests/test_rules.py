import unittest
from app.rules import analyze_text, find_signals, detect_language_hint

class ScamRulesTests(unittest.TestCase):
    def test_upi_pin_is_high(self):
        result = analyze_text("Someone asked for my UPI PIN to receive money")
        self.assertEqual(result["risk_level"], "HIGH")
        self.assertIn("UPI_PIN", [s["code"] for s in result["signals"]])

    def test_otp_is_high(self):
        result = analyze_text("The caller asked me to tell my OTP immediately")
        self.assertEqual(result["risk_level"], "HIGH")

    def test_remote_access_is_detected(self):
        result = analyze_text("Install AnyDesk and share your screen")
        self.assertEqual(result["risk_level"], "HIGH")

    def test_no_match_is_not_safe_claim(self):
        result = analyze_text("I received a normal delivery update")
        self.assertEqual(result["risk_level"], "LOW")
        self.assertIn("not prove it is safe", result["spoken_response"])

    def test_short_input_rejected(self):
        result = analyze_text("hi")
        self.assertFalse(result["ok"])

    def test_tamil_hint(self):
        self.assertEqual(detect_language_hint("எனக்கு OTP கேட்டார்கள்"), "ta")

if __name__ == "__main__":
    unittest.main()
