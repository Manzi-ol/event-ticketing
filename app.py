"""Event Ticketing - Sell tickets, cap capacity and check people in"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row
import uuid


def new_code():
    return uuid.uuid4().hex[:8].upper()

SPEC = {'title': 'Event Ticketing', 'subtitle': 'Sell tickets, cap capacity and check people in', 'tables': {'events': {'label': 'Events', 'display': 'name', 'columns': {'name': {'label': 'Event', 'type': 'text', 'required': True}, 'venue': {'label': 'Venue', 'type': 'text', 'required': True}, 'date': {'label': 'Date', 'type': 'date', 'required': True}, 'capacity': {'label': 'Capacity', 'type': 'integer', 'required': True}, 'price': {'label': 'Price', 'type': 'money', 'required': True}}}, 'tickets': {'label': 'Tickets', 'display': 'code', 'columns': {'event_id': {'label': 'Event', 'type': 'relation', 'relation': 'events', 'display': 'name'}, 'buyer': {'label': 'Buyer', 'type': 'text', 'required': True}, 'qty': {'label': 'Qty', 'type': 'integer', 'required': True}, 'code': {'label': 'Code', 'type': 'text'}, 'checked_in': {'label': 'Checked in', 'type': 'select', 'options': ['no', 'yes']}}}}, 'stats': [{'label': 'Events', 'sql': 'SELECT COUNT(*) FROM events'}, {'label': 'Tickets sold', 'sql': 'SELECT COALESCE(SUM(qty),0) FROM tickets'}, {'label': 'Revenue', 'sql': 'SELECT COALESCE(SUM(t.qty*e.price),0) FROM tickets t JOIN events e ON e.id=t.event_id', 'money': True}], 'seed': {'events': [{'name': 'Kigali Tech Meetup', 'venue': 'Norrsken House', 'date': '2026-12-12', 'capacity': 80, 'price': 5000}, {'name': 'Campus Hack Night', 'venue': 'UR CST', 'date': '2026-12-18', 'capacity': 40, 'price': 0}, {'name': 'Live Jazz Evening', 'venue': 'Inema Arts', 'date': '2026-12-20', 'capacity': 60, 'price': 15000}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    def sold(event_id):
        return one("SELECT COALESCE(SUM(qty),0) AS n FROM tickets WHERE event_id=?", (event_id,))["n"]


    @app.route("/events")
    def events_page():
        items = rows("events")
        body = "<div class='grid'>"
        for e in items:
            left = e["capacity"] - sold(e["id"])
            body += ("<div class='card'><h2>%s</h2><p class='muted'>%s - %s</p>"
                     "<p><strong>%s RWF</strong></p><p>%d of %d seats left</p>"
                     "<form method='post' action='/events/%d/buy'><input name='buyer' placeholder='Your name' required>"
                     "<input name='qty' type='number' min='1' max='%d' value='1' style='margin-top:8px'>"
                     "<button class='btn' type='submit' style='margin-top:8px'%s>Buy tickets</button></form></div>") % (
                kit.esc(e["name"]), kit.esc(e["venue"]), kit.esc(e["date"]), kit.money(e["price"]),
                left, e["capacity"], e["id"], max(left, 1), "" if left > 0 else " disabled")
        body += "</div><p><a class='btn ghost' href='/check-in'>Door check-in</a></p>"
        return page("Events", body, "Tickets are capped by each event's capacity.")


    @app.route("/events/<int:eid>/buy", methods=["POST"])
    def buy(eid):
        event = get_row("events", eid)
        if not event:
            return page("Not found", "<p>Event not found.</p>"), 404
        buyer = request.form.get("buyer", "").strip()
        try:
            qty = int(request.form.get("qty", "0"))
        except ValueError:
            qty = 0
        left = event["capacity"] - sold(eid)
        if not buyer:
            flash("Buyer name is required.", "error")
        elif qty <= 0 or qty > left:
            flash("Only %d seat(s) left." % left, "error")
        else:
            code = new_code()
            insert("tickets", {"event_id": eid, "buyer": buyer, "qty": qty, "code": code, "checked_in": "no"})
            flash("Ticket %s confirmed for %s." % (code, buyer), "success")
        return redirect("/events")


    @app.route("/check-in", methods=["GET", "POST"])
    def check_in():
        result = ""
        if request.method == "POST":
            code = request.form.get("code", "").strip().upper()
            ticket = one("SELECT * FROM tickets WHERE code=?", (code,))
            if not ticket:
                result = "<div class='flash error'>Unknown ticket code.</div>"
            elif ticket["checked_in"] == "yes":
                result = "<div class='flash error'>That ticket was already used.</div>"
            else:
                execute("UPDATE tickets SET checked_in='yes' WHERE id=?", (ticket["id"],))
                result = "<div class='flash success'>Welcome %s - %d guest(s).</div>" % (kit.esc(ticket["buyer"]), ticket["qty"])
        body = result + "<form method='post' class='card'><label>Ticket code</label><input name='code' required>" \
               "<button class='btn' type='submit' style='margin-top:12px'>Check in</button></form>"
        return page("Door check-in", body, "Each code can be used once.")
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
