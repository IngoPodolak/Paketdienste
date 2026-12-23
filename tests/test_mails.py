"""Mailmuster je Dienst. Aufbau wie im Original, alle Namen und Nummern erfunden."""
from datetime import date, datetime

import pytest

from custom_components.paketdienste.parsers import carrier_of, find_window, parse_mail, source_of, tracking_url

from .conftest import TZ, mail

AMZ = "https://www.amazon.de/gp/r.html?U=https%3A%2F%2Fwww.amazon.de%2Fprogress-tracker%2Fpackage%3ForderId%3D028-1111111-2222222%26packageIndex%3D0%26shipmentId%3DTabc123X%26vt%3DN"
D20 = "00340434000000000017"
H20 = "H1000000000000000017"


def run(*args, **kw):
    return parse_mail(mail(*args, **kw), TZ)


CASES = [
    ("amazon_versendet", ("versandbestaetigung@amazon.de", "Versendet: „Muster Thermobox...“",
     "Dein Paket wurde versendet! / Zustellung: 23. Dezember - 28. Dezember / Bestellnr. \u202b028-1111111-2222222 / Lieferung verfolgen / Muster Thermobox Gross / Menge: 1", "2026-12-18T10:00", (AMZ,)),
     dict(carrier="amazon", status="in_transit", order="028-1111111-2222222", shipment="Tabc123X", contents="Muster Thermobox Gross"), ("2026-12-23T00:00", "2026-12-28T23:59", False)),
    ("amazon_zustellung", ("shipment-tracking@amazon.de", "In Zustellung: „Muster...“", "Zustellung heute 15:15 - 18:15 / Bestellnr. 028-1111111-2222222", "2026-12-16T10:35", (AMZ,)),
     dict(status="out_for_delivery"), ("2026-12-16T15:15", "2026-12-16T18:15", True)),
    ("amazon_geliefert", ("order-update@amazon.de", "Geliefert: \"Muster...“", "Heute zugestellt / Bestellnr. 028-1111111-2222222", "2026-12-16T17:56", (AMZ,)), dict(status="delivered"), None),
    ("amazon_abholung", ("pickup-point@amazon.de", "Paket zur Abholung bereit: Amazon Locker - Muster Abholung am 12. Dezember", "Dein Abholcode ist 123456 / Abholung am 12. Dezember / Bestellnr. 028-1111111-2222222", "2026-12-09T16:00", (AMZ,)),
     dict(status="at_pickup_point", pickup_point="Amazon Locker - Muster", pickup_until=date(2026, 12, 12)), None),
    ("dhl_angekuendigt", ("paketankuendigung@dhl.de", "Ihre Muster GmbH Sendung ist unterwegs", f"Ihre Muster GmbH Sendung ist unterwegs und wird Ihnen voraussichtlich / — / am Donnerstag, den 24.12. / — / zugestellt. / Ihre Sendungsnummer / {D20}", "2026-12-22T20:46"),
     dict(carrier="dhl", status="in_transit", tracks=[D20], sender="Muster GmbH"), ("2026-12-24T00:00", "2026-12-24T23:59", False)),
    ("dhl_heute", ("livetracking@dhl.de", "Ihre Muster GmbH Muster GmbH Sendung kommt heute - Jetzt Live verfolgen...", f"Ihre Muster GmbH Muster GmbH Sendung wird Ihnen / heute zwischen 13:05 - 14:35 Uhr / durch Ihre Zustellkraft zugestellt. / Ihre Sendungsnummer / {D20}", "2026-12-19T10:21"),
     dict(status="out_for_delivery", sender="Muster GmbH"), ("2026-12-19T13:05", "2026-12-19T14:35", True)),
    ("dhl_verspaetet", ("sendungsupdate@dhl.de", "Ihre Muster GmbH Sendung verzögert sich", f"Ihr neuer voraussichtlicher Zustelltag ist / — Mittwoch, der 02.12. — / Ihre Sendungsnummer / {D20}", "2026-12-01T11:30"),
     dict(status="in_transit"), ("2026-12-02T00:00", "2026-12-02T23:59", False)),
    ("dhl_zugestellt", ("zustellung@dhl.de", "Ihre Muster GmbH Sendung liegt am gewünschten Ablageort", f"Ihre Sendungsnummer / {D20}"), dict(status="delivered"), None),
    ("dpd_bald", ("noreply@service.dpd.de", "Bald ist Ihr DPD Paket da", "Ihre Sendung stellen wir in 1-2 Werktagen zu. / Versender &amp; Paketnummer: / Muster GmbH / 01570000000017", "2026-01-20T17:36"),
     dict(carrier="dpd", status="in_transit", tracks=["01570000000017"], sender="Muster GmbH"), ("2026-01-21T00:00", "2026-01-22T23:59", False)),
    ("dpd_heute", ("noreply@service.dpd.de", "Zwischen 10:49 und 12:49 Uhr kommt Ihr DPD Paket", "Ihr Paket kommt heute zwischen 10:49 und 12:49 Uhr. / Versender &amp; Paketnummer: / Muster GmbH / 01570000000017", "2026-11-07T09:12"),
     dict(status="out_for_delivery"), ("2026-11-07T10:49", "2026-11-07T12:49", True)),
    ("dpd_da", ("noreply@service.dpd.de", "Die Abstellung Ihres DPD Pakets ist erfolgt", "Versender &amp; Paketnummer: / Muster GmbH / 01570000000017"), dict(status="delivered"), None),
    ("gls_uebergeben", ("no-reply@gls-pakete.de", "📦 Dein Paket wird in wenigen Tagen zugestellt", "Voraussichtliche Lieferung / 1 bis 3 Werktage / Sendungsnummer / 50000000017 (Referenz: 1) / Versender / Muster GmbH", "2026-07-06T16:55"),
     dict(carrier="gls", status="in_transit", tracks=["50000000017"], sender="Muster GmbH"), ("2026-07-07T00:00", "2026-07-09T23:59", False)),
    ("gls_abholen", ("no-reply@gls-pakete.de", "📦 Dein GLS Paket muss abgeholt werden!", "Zugestellt an einen GLS Paketshop / Muster Kiosk / Abholen vor Donnerstag, 24. Dezember / Sendungsnummer / 50000000017 (ABCDEFGH) / Versender / Muster GmbH", "2026-12-20T15:07"),
     dict(status="at_pickup_point", pickup_point="Muster Kiosk", pickup_until=date(2026, 12, 23)), None),
    ("gls_zugestellt", ("no-reply@gls-pakete.de", "📦 Dein Paket wurde erfolgreich zugestellt", "Sendungsnummer / 50000000017"), dict(status="delivered"), None),
    ("hermes_weg", ("noreply@paketankuendigung.myhermes.de", "Deine Hermes Sendung von Muster ist auf dem Weg", f"deine Sendung von Muster ist unterwegs. / Voraussichtliche Zustellung am / Freitag, 29.05.2026 / zwischen 09:35 und 13:35 Uhr / Sendungsnummer {H20}", "2026-05-28T14:19"),
     dict(carrier="hermes", status="in_transit", tracks=[H20], sender="Muster"), ("2026-05-29T09:35", "2026-05-29T13:35", True)),
    ("ups_morgen", ("mcinfo@ups.com", "UPS Update: Paket ist morgen für die Zustellung terminiert", "Sobald wir Ihr MUSTER SRO Paket erhalten haben / Geschätzte Zustellung / Dienstag 24/02/2026 / zwischen 09:45 - 13:45 / 1Z0000000000000017", "2026-02-23T16:27"),
     dict(carrier="ups", status="in_transit", sender="MUSTER SRO"), ("2026-02-24T09:45", "2026-02-24T13:45", True)),
    ("fedex_hermes", ("noreply@fedex.com", "Ihr Paket wird von unserem lokalen Anbieter geliefert: Hermes", f"Hermes SENDUNGSVERFOLGUNGSNUMMER / {H20} / FEDEX SENDUNGSVERFOLGUNGSNUMMER / 800000000017 / ABSENDER / MUSTER B.V.", "2026-05-27T17:00"),
     dict(carrier="hermes", status="in_transit", tracks=[H20, "800000000017"]), None),
    ("aliexpress", ("transaction@notice.aliexpress.com", f"Paket {D20} wird zugestellt", "Paketinfos / . / Muster Zange / x1", "2026-08-13T13:45", ("https://www.aliexpress.com/p/tracking/index.html?tradeOrderId=3070000000000017",)),
     dict(shop="aliexpress", carrier="dhl", status="in_transit", tracks=[D20], order="3070000000000017", contents="Muster Zange"), None),
    ("temu", ("temu@orders.temu.com", "Die Bestellung wurde versandt und die DHL Paket Sendungsnummer ist verfügbar (Bestellnummer: Nr. PO-076-20000000000000017)", f"Die DHL Paket Sendungsnummer ist {D20}."),
     dict(shop="temu", carrier="dhl", tracks=[D20], order="PO-076-20000000000000017", status="in_transit"), None),
    ("banggood", ("trigger@deals.banggood.com", "Herzliche Glückwünsche! Ihre Bestellung 110000017 wurde versendet!", "Die voraussichtliche Ankunftszeit beträgt 2026-09-10. / Gesamt: US$1 / Muster Licht", "2026-07-14T09:09"),
     dict(shop="banggood", carrier=None, order="110000017", contents="Muster Licht"), ("2026-09-10T00:00", "2026-09-10T23:59", False)),
    ("joybuy", ("contact@joybuy.com", "Joybuy", "Ihr Joybuy-Paket ist unterwegs! / Bestellnummer: / DO200000000000000000000017). / Voraussichtliche Lieferzeit: / 12/11 15:45 - 17:15. / Abholcode: 1111 / Sendungsnummer: JDW200000000017", "2026-11-12T09:49"),
     dict(shop="joybuy", carrier="joybuy", status="out_for_delivery", tracks=["JDW200000000017"]), ("2026-11-12T15:45", "2026-11-12T17:15", True)),
]


@pytest.mark.parametrize(("args", "want", "window"), [c[1:] for c in CASES], ids=[c[0] for c in CASES])
def test_mail(args, want, window):
    got = run(*args)
    assert got is not None
    assert {k: getattr(got, k) for k in want} == want
    if window:
        assert (got.planned_from.strftime("%Y-%m-%dT%H:%M"), got.planned_to.strftime("%Y-%m-%dT%H:%M"), got.exact) == window
    else:
        assert got.planned_from is None


@pytest.mark.parametrize("args", [
    ("bestellbestaetigung@amazon.de", "Bestellt: „Muster...“", "Bestellnr. 028-1111111-2222222"),
    ("contact@joybuy.com", "Ihre Bestellung wurde aufgegeben! (Bestellung #1)", "Bestellnummer: / 1060000000000000017"),
    ("kunden@feedback.dpd.de", "Wie zufrieden waren Sie mit Ihrer Zustellung?", "Ihr Feedback / 01570000000017"),
    ("no-reply@gls-pakete.de", "Serviceanfrage an GLS", "Sendungsnummer / 50000000017"),
    ("paket@dhl.de.example.com", "Ihre Sendung ist unterwegs", f"Ihre Sendungsnummer / {D20}"),
])
def test_ignored(args):
    assert run(*args) is None


def test_sender_domain_is_strict():
    assert source_of("x@mail.dhl.de") == "dhl"
    assert source_of("x@notdhl.de") is None
    assert source_of("dhl.de@example.com") is None


def test_abholcode_wird_nicht_uebernommen():
    got = run(*CASES[3][1])
    assert "123456" not in repr(got)


def test_year_change_and_numbers():
    start, _, _ = find_window("Zustellung: 2. Januar", date(2026, 12, 30), TZ)
    assert start == datetime(2027, 1, 2, tzinfo=TZ)
    assert carrier_of("1Z 0000 0000 0000 0017") == "ups"
    assert carrier_of("123456789012") is None
    assert "tracking.dpd.de" in tracking_url("dpd", "0157")
