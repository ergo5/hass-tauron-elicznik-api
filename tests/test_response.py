import unittest

from custom_components.tauron_elicznik_api.api.response import (
    AuthenticationRequired, ResponseError, ServiceUnavailable, decode_energy,
)


class ResponseTests(unittest.TestCase):
    def test_key_order_and_whitespace(self):
        body = '  {"data": {"sum": 0}, "success": true}'
        self.assertEqual(decode_energy(200, body), {"sum": 0})

    def test_outage_and_rate_limit(self):
        for status in (200, 429, 500, 503):
            with self.subTest(status=status), self.assertRaises(ServiceUnavailable):
                decode_energy(status, "  <html>Maintenance</html>")

    def test_session_expired(self):
        with self.assertRaises(AuthenticationRequired):
            decode_energy(401, "")

    def test_bad_envelope_is_not_zero_usage(self):
        for body in ("private-marker", "[]", '{"success":false}',
                     '{"success":true,"data":[]}', '{"success":1,"data":{}}'):
            with self.subTest(body=body), self.assertRaises(ResponseError) as err:
                decode_energy(200, body)
            self.assertNotIn("private-marker", str(err.exception))
