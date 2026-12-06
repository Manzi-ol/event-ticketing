import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

class TicketTests(AppCase):
    def test_events_render(self):
        self.assertIn(b"Kigali Tech Meetup", self.c.get("/events").data)

    def test_buy_caps_capacity(self):
        self.c.post("/events/2/buy", data={"buyer": "Jean", "qty": "99"})
        self.assertIn(b"Only 40 seat", self.c.get("/events").data)

    def test_unique_code_and_checkin(self):
        self.c.post("/events/1/buy", data={"buyer": "Aline", "qty": "2"})
        code = self.c.get("/t/tickets/").data.split(b"<td>")[-3]
        # Read the code from SQL directly through a fresh request instead of parsing HTML.
        with self.app.app_context():
            import kit
            code = kit.one("SELECT code FROM tickets ORDER BY id DESC LIMIT 1")["code"]
        r = self.c.post("/check-in", data={"code": code})
        self.assertIn(b"Welcome Aline", r.data)
        r = self.c.post("/check-in", data={"code": code})
        self.assertIn(b"already used", r.data)

    def test_revenue_stat(self):
        self.c.post("/events/3/buy", data={"buyer": "Eric", "qty": "2"})
        self.assertIn(b"30,000.00", self.c.get("/").data)

    def test_buyer_required(self):
        self.c.post("/events/1/buy", data={"buyer": "", "qty": "1"})
        self.assertIn(b"Buyer name is required", self.c.get("/events").data)
