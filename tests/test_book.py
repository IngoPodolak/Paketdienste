"""Zusammenführung der Quellen."""
from datetime import datetime, timedelta

from custom_components.paketdienste.book import ParcelBook
from custom_components.paketdienste.parsers import parse_mail

from .conftest import TZ, mail
from .test_mails import AMZ, CASES, D20, H20

BY = {c[0]: c[1] for c in CASES}


def book(*names):
    b = ParcelBook(TZ)
    for n in names:
        b.apply_mail(parse_mail(mail(*BY[n]), TZ))
    b.link_amazon()
    return b


def at(text):
    return datetime.fromisoformat(text).replace(tzinfo=TZ)


def one(b, when):
    views = b.views(at(when))
    assert len(views) == 1, [v["title"] for v in views]
    return views[0]


def test_amazon_lifecycle():
    b = book("amazon_versendet")
    assert one(b, "2026-12-18T12:00")["planned_to"].startswith("2026-12-28")
    b.apply_mail(parse_mail(mail("shipment-tracking@amazon.de", "In Zustellung: „Muster...“", "Zustellung heute 15:15 - 18:15 / Bestellnr. 028-1111111-2222222", "2026-12-23T09:00", (AMZ,)), TZ))
    v = one(b, "2026-12-23T10:00")
    assert (v["status"], v["today"], v["exact"], v["title"]) == ("out_for_delivery", True, True, "Muster Thermobox Gross")
    b.apply_mail(parse_mail(mail("order-update@amazon.de", "Geliefert: „Muster...“", "Bestellnr. 028-1111111-2222222", "2026-12-23T16:00", (AMZ,)), TZ))
    assert one(b, "2026-12-23T17:00")["status"] == "delivered"


def test_shop_and_carrier_are_one_parcel():
    b = book("temu", "dhl_angekuendigt", "dhl_heute")
    v = one(b, "2026-12-19T11:00")
    assert (v["carrier"], v["shop"], v["tracking_number"]) == ("dhl", "temu", D20)


def test_fedex_becomes_hermes():
    b = book("fedex_hermes", "hermes_weg")
    v = one(b, "2026-05-28T15:00")
    assert v["carrier"] == "hermes" and v["tracking_number"] == H20 and v["exact"]


def test_old_mail_does_not_win():
    b = book("dhl_angekuendigt", "dhl_heute")
    assert one(b, "2026-12-22T21:00")["planned_from"].startswith("2026-12-24")


def test_unconfirmed_delivery_is_not_shown_as_today():
    b = book("dpd_heute")
    assert one(b, "2026-11-07T10:00")["status"] == "out_for_delivery"
    v = one(b, "2026-11-08T10:00")
    assert (v["status"], v["today"], v["overdue"]) == ("in_transit", False, True)
    b.cleanup(at("2026-11-13T10:00"))
    assert not b.views(at("2026-11-13T10:00"))


def test_two_parcels_of_one_order_stay_apart():
    b = book("aliexpress")
    other = D20[:-1] + "8"
    b.apply_mail(parse_mail(mail("transaction@notice.aliexpress.com", f"Paket {other} wird zugestellt", "x", "2026-08-13T14:00", ("https://www.aliexpress.com/p?tradeOrderId=3070000000000017",)), TZ))
    assert len(b.views(at("2026-08-13T15:00"))) == 2


def test_amazon_by_dpd_counts_once():
    b = ParcelBook(TZ)
    b.apply_mail(parse_mail(mail("versandbestaetigung@amazon.de", "Versendet: „Muster...“", "Zustellung: 7. November / Bestellnr. 028-1111111-2222222", "2026-11-06T09:00", (AMZ,)), TZ))
    b.apply_mail(parse_mail(mail("noreply@service.dpd.de", "Zwischen 10:49 und 12:49 Uhr kommt Ihr DPD Paket", "Ihr Paket kommt heute zwischen 10:49 und 12:49 Uhr. / Versender &amp; Paketnummer: / Amazon EU Sarl / 01570000000017", "2026-11-07T09:12"), TZ))
    b.link_amazon()
    v = one(b, "2026-11-07T10:00")
    assert (v["carrier"], v["shop"], v["title"], v["exact"]) == ("dpd", "amazon", "Muster", True)
    b.apply_mail(parse_mail(mail("order-update@amazon.de", "Geliefert: „Muster...“", "Bestellnr. 028-1111111-2222222", "2026-11-07T12:00", (AMZ,)), TZ))
    assert one(b, "2026-11-07T12:30")["status"] == "delivered"


def test_live_stops_and_progress():
    b = book("dhl_heute")
    now = at("2026-12-19T11:00")
    p = {"slug": "dhl", "carrier": "DHL", "barcode": D20, "status": "out_for_delivery", "stops": 20, "stops_min": True,
         "planned_from": "2026-12-19T00:00:00+01:00", "planned_to": "2026-12-19T23:59:59+01:00"}
    b.sync_live([p], {"dhl"}, now)
    v = one(b, "2026-12-19T11:00")
    # Uhrzeit aus der Mail bleibt, Stopps kommen vom Dienst.
    assert (v["exact"], v["stops"], v["stops_min"], v["progress"]) == (True, 20, True, 60)
    b.sync_live([{**p, "stops": 5, "stops_min": False}], {"dhl"}, now)
    assert one(b, "2026-12-19T11:00")["progress"] == 88
    b.sync_live([], set(), now)
    assert one(b, "2026-12-19T11:00")["live"]
    b.sync_live([], {"dhl"}, now)
    assert one(b, "2026-12-19T11:00")["live"] is False


def test_live_only_parcel_disappears():
    b = ParcelBook(TZ)
    now = at("2026-12-19T11:00")
    b.sync_live([{"slug": "ups", "carrier": "UPS", "barcode": "1Z0000000000000017", "status": "in_transit"}], {"ups"}, now)
    assert len(b.views(now)) == 1
    b.sync_live([], {"ups"}, now)
    assert not b.views(now)


def test_joybuy_done_without_matching_number():
    b = book("joybuy")
    b.apply_mail(parse_mail(mail("contact@joybuy.com", "Ihre Joybuy-Bestellung wurde abgeschlossen", "erfolgreich geliefert / Bestellnummer: / 1060000000000000017", "2026-11-12T14:00"), TZ))
    assert one(b, "2026-11-12T15:00")["status"] == "delivered"


def test_order_and_cleanup():
    b = book("dhl_angekuendigt", "gls_abholen", "amazon_versendet")
    b.add("1Z0000000000000017", None, "Handeintrag", at("2026-12-22T09:00"))
    names = [v["carrier"] for v in b.views(at("2026-12-22T21:00"))]
    assert names == ["gls", "dhl", "amazon", "ups"]
    b.cleanup(at("2026-12-22T21:00") + timedelta(days=60))
    assert not b.records


def test_expired_pickup_disappears():
    b = book("gls_abholen")
    b.cleanup(at("2026-12-25T10:00"))
    assert len(b.records) == 1
    b.cleanup(at("2026-12-26T10:00"))
    assert not b.records


def test_delivered_without_time_uses_last_mail():
    b = book("gls_uebergeben")
    now = at("2026-07-20T10:00")
    b.sync_live([{"slug": "gls", "barcode": "50000000017", "status": "delivered"}], {"gls"}, now)
    v = one(b, "2026-07-20T10:00")
    assert v["delivered_at"].startswith("2026-07-06") and v["history"][-1]["status"] == "delivered"
    b.sync_live([{"slug": "gls", "barcode": "50000000017", "status": "delivered"}], {"gls"}, at("2026-07-21T10:00"))
    assert one(b, "2026-07-21T10:00")["delivered_at"].startswith("2026-07-06")


def test_delivered_while_watching_uses_now():
    b = book("gls_uebergeben")
    p = {"slug": "gls", "barcode": "50000000017", "status": "out_for_delivery"}
    b.sync_live([p], {"gls"}, at("2026-07-07T09:00"))
    b.sync_live([{**p, "status": "delivered"}], {"gls"}, at("2026-07-07T11:00"))
    assert one(b, "2026-07-07T11:00")["delivered_at"].startswith("2026-07-07T11:00")
