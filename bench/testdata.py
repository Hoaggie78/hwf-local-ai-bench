"""Made-up test data with answer keys. Deterministic: the same files every run, so results are comparable.

Three business tasks:
  emails    50 short emails to a small business, each labelled P1-P4
  document  a ~5,000-word made-up commercial lease with 5 facts a summary must keep
  invoices  10 made-up invoices with vendor, date and total to extract
Nothing here is real: names, businesses and numbers are invented.
"""
import json
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

PRIORITY_RULES = """P1 = needs action today: an angry or stuck customer, money at risk (failed payment, overdue final notice), safety or a broken essential (walk-in cooler down, leak, power).
P2 = needs a reply this week: quotes, bookings, supplier questions, staff scheduling.
P3 = for information, no reply needed: receipts, confirmations, newsletters from groups you belong to.
P4 = junk: sales pitches, promotions, spam."""

EMAILS = {
    "P1": [
        ("Walk-in cooler not cooling", "Hi, the walk-in is reading 52F this morning and the compressor is clicking. Can someone come today? We have $3,000 of product in there."),
        ("Payment failed: action required today", "Your card payment of $412.18 for merchant services failed. Update your payment method today to avoid interruption."),
        ("Wrong order delivered for tonight's event", "We picked up the catering order for 40 people and it's the vegetarian menu, not ours. The event starts at 6. Please call me."),
        ("Water coming through the ceiling", "There's water dripping from the ceiling above the register. It's getting worse. What should we do?"),
        ("FINAL NOTICE: utility disconnection", "This is a final notice. Your account is 45 days past due and service will be disconnected on Friday unless paid."),
        ("Customer allergic reaction", "A customer says they had a reaction to the soup at lunch. They're asking what was in it. Please call back ASAP."),
        ("POS down, can't take cards", "None of the card readers are connecting. We have a line of customers. Help!"),
        ("Employee hurt on shift", "Marco cut his hand badly on the slicer. He's on his way to urgent care. What forms do we need?"),
        ("Bank: suspicious transfer on your account", "We noticed a $2,400 transfer you may not have made. Please confirm today by calling the number on your card."),
        ("Freezer alarm going off", "The freezer alarm has been going off since 5am and the display says 20F. Should we move everything?"),
        ("Guest locked out of room 4", "Our guest arrived and the door code doesn't work. They're standing outside in the rain."),
        ("Health inspector here now", "The county inspector just walked in for an unannounced inspection. Where's the temperature log?"),
    ],
    "P2": [
        ("Quote request: catering for 60", "Could you send a quote for a lunch for 60 people on the 18th? Sandwiches and salads, delivered to our office in Eureka."),
        ("Booking for next weekend", "Do you have a room for two nights next Friday and Saturday? Two adults, one dog."),
        ("Supplier price change", "Starting next month our case price for organic flour goes from $38 to $41. Let us know if you'd like to lock in current pricing."),
        ("Can I swap shifts Thursday?", "Hi, could I swap my Thursday close with Jamie's Saturday open? We both agreed."),
        ("Question about wholesale", "We run a small grocery in Arcata and want to carry your jam. What are your wholesale terms?"),
        ("Event sponsorship", "The Arcata farmers market is looking for sponsors for the summer season. Would you like to sponsor a week?"),
        ("Invoice question", "On invoice 1043 the delivery fee looks doubled. Can you check before we pay?"),
        ("Job application: line cook", "I saw your post for a line cook. I have three years of experience. When could I come in?"),
        ("Gift cards for staff party", "We'd like to buy 25 gift cards at $20 each for our staff party in two weeks. Is a discount possible?"),
        ("Reschedule our appointment", "Can we move Tuesday's consultation to Wednesday afternoon?"),
        ("Menu for rehearsal dinner", "We're planning a rehearsal dinner for 30 in May. Could we see a sample menu and pricing?"),
        ("Landlord: annual inspection", "I'd like to schedule the annual walkthrough sometime in the next two weeks. What days work?"),
        ("Bulk order of mugs", "Could you make 40 mugs with our logo for a conference next month? What would that cost?"),
    ],
    "P3": [
        ("Your receipt from Restaurant Depot", "Thanks for your purchase. Receipt total: $286.40. No action needed."),
        ("Order shipped", "Your order of 12 boxes of to-go containers has shipped and will arrive Tuesday."),
        ("Chamber of Commerce monthly newsletter", "This month: new members, the mixer schedule and a reminder about the holiday lights contest."),
        ("Payroll processed", "Payroll for the period ending the 15th has been processed. Direct deposits will arrive Friday."),
        ("Thanks for the great dinner!", "Just wanted to say the dinner last night was wonderful. We'll be back!"),
        ("Your monthly statement is ready", "Your merchant services statement for last month is now available online."),
        ("Reservation confirmed", "Your table for 6 on Saturday at 7pm is confirmed. See you then."),
        ("Software update completed", "Your POS system was updated overnight. No action is needed."),
        ("Delivery completed", "Your produce delivery was signed for at 7:42am by Dana."),
        ("Insurance policy documents", "Attached are your renewed policy documents for your records."),
        ("Farmers market vendor map", "Here's the vendor map for this Saturday's market. Your booth is number 14."),
        ("Bank deposit received", "A deposit of $1,203.55 was posted to your account today."),
        ("Tax filing confirmation", "Your quarterly sales tax return was received. Confirmation number 88-2231."),
    ],
    "P4": [
        ("Boost your Google ranking today!!!", "We guarantee first page results in 7 days. Reply YES for a free audit."),
        ("Limited time: 70% off restaurant supplies", "Our biggest sale of the year ends tonight. Stock up now!"),
        ("You've won a free cruise", "Congratulations! Click here to claim your free cruise for two."),
        ("Increase sales with our AI chatbot", "Our chatbot answers customers 24/7. Book a demo this week and get a month free."),
        ("Your website is losing customers", "We noticed issues with your website. Let our experts redesign it for only $99/month."),
        ("Get a business loan in 24 hours", "Pre-approved for up to $250,000. No credit check. Apply now."),
        ("Exclusive offer for restaurant owners", "Switch your credit card processing and save up to 40%. Limited spots."),
        ("Buy 10,000 Instagram followers", "Grow your business instantly with real followers. Packages from $29."),
        ("Re: your invoice (unknown sender)", "Please see the attached invoice and pay promptly. Click the link to view."),
        ("Webinar: 10 secrets of top restaurants", "Join our free webinar to learn the secrets top owners won't tell you."),
        ("Your domain is expiring (not your registrar)", "Renew your domain listing now to avoid losing your search position."),
        ("Cheap printer ink", "Save 80% on printer ink. Free shipping on orders over $25."),
    ],
}

LEASE_FACTS = [
    # (fact id, what a correct summary must mention, accepted spellings)
    ("rent", "monthly rent of $2,150", ["2,150", "2150"]),
    ("due", "rent due on the 5th of the month", ["5th", "fifth"]),
    ("late_fee", "late fee of $75 after 3 days", ["$75", "75 dollars"]),
    ("term_end", "lease ends August 31, 2027", ["August 31, 2027", "2027-08-31", "8/31/2027", "Aug 31, 2027", "August 31st, 2027"]),
    ("notice", "60 days' written notice to not renew", ["60 days", "sixty days", "60-day"]),
]

LEASE_SECTIONS = [
    ("Parties", "This Commercial Lease is made between Redwood Plaza Holdings LLC (Landlord) and Northtown Coffee (Tenant), both made up for this test, for the premises at Suite 4, 210 Example Street, Arcata, California (the Premises)."),
    ("Term", "The term of this Lease begins on September 1, 2024 and ends on August 31, 2027, unless ended earlier under this Lease."),
    ("Rent", "Tenant shall pay monthly rent of $2,150, due on the 5th day of each calendar month, paid by bank transfer to the account Landlord names in writing."),
    ("Late charges", "If rent is not received within 3 days after it is due, Tenant shall pay a late fee of $75. Repeated late payment is a default under the Default section."),
    ("Renewal and notice", "Either party may decline to renew this Lease by giving the other at least 60 days' written notice before the end of the term. Without such notice the Lease continues month to month at the same rent."),
    ("Use", "Tenant may use the Premises only as a coffee shop and bakery and for related retail sales, and for no other purpose without Landlord's written consent."),
    ("Utilities", "Tenant pays for electricity, gas, internet and trash service for the Premises. Landlord pays water and sewer for the building."),
    ("Repairs", "Tenant keeps the interior in good repair. Landlord maintains the roof, structure, exterior walls and building systems serving more than one tenant."),
    ("Insurance", "Tenant carries general liability insurance with limits of at least one million dollars per occurrence and names Landlord as additional insured."),
    ("Signs", "Tenant may install signs that follow city rules and the building's sign plan, after Landlord approves the design in writing."),
    ("Alterations", "Tenant may not make structural changes without written consent. Cosmetic changes costing less than a modest amount do not need consent."),
    ("Assignment", "Tenant may not assign this Lease or sublet any part of the Premises without Landlord's written consent, which Landlord will not unreasonably withhold."),
    ("Default", "If Tenant fails to pay rent when due or breaks another promise in this Lease and does not fix it within the time the law allows, Landlord may use the remedies the law provides."),
    ("Access", "Landlord may enter the Premises with reasonable notice to inspect, repair or show the space, except in an emergency."),
    ("Security deposit", "Tenant has paid a security deposit equal to one month's rent, held by Landlord and returned as the law requires after the Lease ends."),
    ("Hours", "Tenant will keep regular business hours posted on the door and will not leave the Premises vacant for more than thirty consecutive days."),
    ("Parking", "Tenant and its customers may use the shared parking lot in common with other tenants, as posted."),
    ("Notices", "Notices under this Lease must be in writing and delivered by hand, by mail, or by email to the addresses each party gives."),
]

FILLER = ("The parties agree that headings are for convenience only and do not change the meaning of any section. "
          "Each party had the chance to review this Lease with advisers of its choosing. If any part of this Lease is "
          "found unenforceable, the rest remains in effect. This Lease is the whole agreement between the parties about "
          "the Premises and replaces earlier discussions. Changes must be in writing and signed by both parties. ")

INVOICES = [
    ("Humboldt Produce Co.", "2026-11-03", "1,284.50"),
    ("Coastal Paper Supply", "2026-11-05", "312.00"),
    ("Eel River Dairy", "2026-11-07", "876.25"),
    ("North Coast Linen Service", "2026-11-10", "145.80"),
    ("Trinity Coffee Roasters", "2026-11-12", "2,040.00"),
    ("Arcata Hardware", "2026-11-14", "58.67"),
    ("Redwood Waste Services", "2026-11-15", "220.00"),
    ("Mad River Bakery Supply", "2026-11-18", "967.40"),
    ("Samoa Seafood Wholesale", "2026-11-20", "1,512.90"),
    ("Fortuna Electric Repair", "2026-11-24", "430.00"),
]


def emails():
    rng = random.Random(7)
    items = [{"id": f"e{i+1:02d}", "subject": s, "body": b, "label": label}
             for label, pairs in EMAILS.items() for i, (s, b) in enumerate(pairs)]
    rng.shuffle(items)
    for i, it in enumerate(items, 1):
        it["id"] = f"e{i:02d}"
    return items[:50]


def lease_text():
    parts = ["COMMERCIAL LEASE (made-up test document)\n"]
    for n, (title, text) in enumerate(LEASE_SECTIONS, 1):
        parts.append(f"\n{n}. {title}\n{text} " + FILLER * 3)
    return "".join(parts)


def invoice_texts():
    out = []
    for i, (vendor, date, total) in enumerate(INVOICES, 1):
        y, m, d = date.split("-")
        lines = [("Delivery and service", "18.00"), ("Supplies as ordered", "see total")]
        out.append({
            "id": f"inv{i:02d}",
            "text": (f"{vendor}\n123 Example Rd, Humboldt County, CA\nINVOICE #{4400 + i}\n"
                     f"Invoice date: {int(m)}/{int(d)}/{y}\nBill to: Northtown Coffee (made up)\n"
                     f"Terms: Net 15\n\nDescription                Amount\n"
                     + "\n".join(f"{a:<26} {b}" for a, b in lines)
                     + f"\n\nAMOUNT DUE: ${total}\nThank you for your business."),
            "answer": {"vendor": vendor, "date": date, "total": total.replace(",", "")},
        })
    return out


def write_all():
    DATA.mkdir(parents=True, exist_ok=True)
    em = emails()
    (DATA / "emails.json").write_text(json.dumps(em, indent=1))
    (DATA / "lease.txt").write_text(lease_text())
    (DATA / "lease_facts.json").write_text(json.dumps(LEASE_FACTS, indent=1))
    (DATA / "invoices.json").write_text(json.dumps(invoice_texts(), indent=1))
    return len(em), len(lease_text().split())


if __name__ == "__main__":
    n, words = write_all()
    print(f"wrote {n} emails, a {words}-word lease, {len(INVOICES)} invoices to {DATA}")
