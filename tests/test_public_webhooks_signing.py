import unittest

from layi.api.public_webhooks import build_public_webhook_headers, sign_public_webhook


class TestPublicWebhookSigning(unittest.TestCase):
    def test_sign_matches_expected(self):
        secret = "shhh"
        timestamp = 1700000000
        body = b"{\"hello\":\"world\"}"

        sig = sign_public_webhook(secret=secret, timestamp=timestamp, body=body)
        self.assertEqual(len(sig), 64)

        headers = build_public_webhook_headers(secret=secret, body=body, timestamp=timestamp)
        self.assertEqual(headers["X-Amos-Timestamp"], str(timestamp))
        self.assertEqual(headers["X-Amos-Signature"], sig)


if __name__ == "__main__":
    unittest.main()
