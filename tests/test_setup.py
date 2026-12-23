"""In einem echten Home Assistant: Einrichtung, Sensoren, Kalender, Aktionen."""
from datetime import datetime, timedelta
from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.paketdienste.const import CONF_MAIL, DOMAIN
from custom_components.paketdienste.mailbox import MailAuthError, _criteria, encode_folder

from .conftest import mail
from .test_mails import CASES, D20, H20

BY = {c[0]: c[1] for c in CASES}
FETCH = "custom_components.paketdienste.coordinator.fetch"
CHECK = "custom_components.paketdienste.config_flow.fetch"
MAIL = {CONF_HOST: "imap.example.com", CONF_PORT: 993, CONF_USERNAME: "a@example.com", CONF_PASSWORD: "x", "folder": "INBOX"}


@pytest.fixture(autouse=True)
async def zone(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Berlin")
    freezer.move_to("2026-12-19T10:30:00+01:00")


async def start(hass, names=(), data=True):
    assert await async_setup_component(hass, "homeassistant", {})
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_MAIL: MAIL} if data else {})
    entry.add_to_hass(hass)
    with patch(FETCH, return_value=([mail(*BY[n]) for n in names], "1", 9)):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    return entry


def entity(hass, key, domain="sensor"):
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    return er.async_get(hass).async_get_entity_id(domain, DOMAIN, f"{entry.entry_id}_{key}")


async def test_sensors_and_calendar(hass):
    await start(hass, ("dhl_heute", "gls_abholen", "amazon_versendet"))
    state = hass.states.get(entity(hass, "parcels"))
    assert state.state == "3"
    assert [p["carrier"] for p in state.attributes["parcels"]] == ["dhl", "gls", "amazon"]
    assert hass.states.get(entity(hass, "today")).state == "1"
    assert hass.states.get(entity(hass, "pickup")).state == "1"
    assert hass.states.get(entity(hass, "next_delivery")).state == "2026-12-19T12:05:00+00:00"
    calendar = entity(hass, "deliveries", "calendar")
    now = dt_util.now()
    reply = await hass.services.async_call(
        "calendar", "get_events",
        {"entity_id": calendar, "start_date_time": now - timedelta(days=1), "end_date_time": now + timedelta(days=30)},
        blocking=True, return_response=True)
    events = reply[calendar]["events"]
    assert {e["summary"] for e in events} == {
        "🟡 DHL: Muster GmbH", "🔵 GLS: Muster GmbH (abholen)", "🟠 Amazon: Muster Thermobox Gross"}
    dhl = next(e for e in events if "DHL" in e["summary"])
    assert dhl["start"].startswith("2026-12-19T13:05")


async def test_services(hass):
    await start(hass, data=False)
    call = lambda s, **d: hass.services.async_call(DOMAIN, s, d, blocking=True)
    await call("add_parcel", tracking_number="0034 0434 0000 0000 0017", name="Geschenk")
    await hass.async_block_till_done()
    parcel = hass.states.get(entity(hass, "parcels")).attributes["parcels"][0]
    assert (parcel["carrier"], parcel["title"], parcel["tracking_number"]) == ("dhl", "Geschenk", D20)
    await call("rename_parcel", parcel=parcel["id"], name="Anders")
    assert hass.states.get(entity(hass, "parcels")).attributes["parcels"][0]["title"] == "Anders"
    await call("mark_delivered", parcel=D20)
    assert hass.states.get(entity(hass, "parcels")).state == "0"
    await call("remove_parcel", parcel=D20)
    assert hass.states.get(entity(hass, "parcels")).attributes["parcels"] == []


async def test_live_source_and_driver(hass):
    source = MockConfigEntry(domain="dhl")
    source.add_to_hass(hass)
    reg = er.async_get(hass)
    sensor = reg.async_get_or_create("sensor", "dhl", "e1_incoming_parcels", config_entry=source).entity_id
    parcel = {"carrier": "DHL", "barcode": D20, "status": "out_for_delivery", "delivered": False, "raw": {"stops_away": 10, "stops_away_is_minimum": True}}
    hass.states.async_set(sensor, "1", {"parcels": [parcel]})
    entry = await start(hass, ("dhl_heute",))
    get = lambda: hass.states.get(entity(hass, "parcels")).attributes["parcels"]
    assert len(get()) == 1 and get()[0]["stops"] == 10 and get()[0]["stops_min"]
    events = []
    hass.bus.async_listen("paketdienste_status_changed", lambda e: events.append(e.data["new_status"]))
    hass.states.async_set(sensor, "1", {"parcels": [{**parcel, "raw": {"stops_away": 3}}]})
    await hass.async_block_till_done()
    assert get()[0]["stops"] == 3 and hass.states.get(entity(hass, "stops")).state == "3"
    hass.states.async_set(sensor, "0", {"parcels": []})
    done = reg.async_get_or_create("sensor", "dhl", "e1_delivered_parcels", config_entry=source).entity_id
    hass.states.async_set(done, "1", {"parcels": [{**parcel, "status": "delivered", "delivered_at": "2026-12-19T13:20:00+01:00"}]})
    with patch(FETCH, return_value=([], "1", 9)):
        await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(entity(hass, "parcels")).state == "0"
    assert events == ["delivered"]


async def test_handover(hass):
    calls = async_mock_service(hass, "hermes", "track_parcel")
    await start(hass, ("hermes_weg", "dhl_heute"))
    assert [c.data["tracking_code"] for c in calls] == [H20]


async def test_mail_failure_keeps_running(hass):
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_MAIL: MAIL})
    entry.add_to_hass(hass)
    with patch(FETCH, side_effect=MailAuthError("nein")):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert hass.states.get(entity(hass, "parcels")).attributes["mail_error"] == "auth"
    flows = hass.config_entries.flow.async_progress()
    assert flows[0]["context"]["source"] == "reauth"
    with patch(CHECK, return_value=([], "1", 0)), patch(FETCH, return_value=([], "1", 0)):
        done = await hass.config_entries.flow.async_configure(flows[0]["flow_id"], {CONF_PASSWORD: "neu"})
        await hass.async_block_till_done()
    assert done["reason"] == "reauth_successful"
    assert entry.data[CONF_MAIL][CONF_PASSWORD] == "neu"


async def test_flow(hass):
    flow = hass.config_entries.flow
    r = await flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    r = await flow.async_configure(r["flow_id"], {"next_step_id": "provider"})
    r = await flow.async_configure(r["flow_id"], {"provider": "gmail"})
    assert r["step_id"] == "gmail" and "apppasswords" in r["description_placeholders"]["google_app"]
    data = {CONF_USERNAME: "a@example.com", CONF_PASSWORD: "abcd\u00a0efgh ijkl\u00a0mnop", "folder": "Pakete"}
    r = await flow.async_configure(r["flow_id"], {**data, CONF_PASSWORD: "mein Passwort 1"})
    assert r["errors"] == {"base": "app_password"}
    with patch(CHECK, side_effect=MailAuthError("nein")):
        r = await flow.async_configure(r["flow_id"], data)
    assert r["errors"] == {"base": "invalid_auth"}
    with patch(CHECK, return_value=([], "1", 0)), patch(FETCH, return_value=([], "1", 0)):
        r = await flow.async_configure(r["flow_id"], data)
        await hass.async_block_till_done()
    assert r["data"][CONF_MAIL][CONF_PASSWORD] == "abcdefghijklmnop"
    entry = r["result"]
    o = await hass.config_entries.options.async_init(entry.entry_id)
    with patch(FETCH, return_value=([], "1", 0)):
        o = await hass.config_entries.options.async_configure(o["flow_id"], {"handover": False, "interval": 10, "days": 14, "delivered_days": 1})
        await hass.async_block_till_done()
    assert entry.options["interval"] == 10


async def test_restart_keeps_parcels(hass, hass_storage):
    entry = await start(hass, ("dhl_heute",))
    await entry.runtime_data._store.async_save({"records": list(entry.runtime_data.book.records.values()), "mail": entry.runtime_data._mail_state})
    with patch(FETCH, return_value=([], "1", 9)) as fetch:
        await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
    assert fetch.call_args.args[3:5] == ("1", 9)
    assert hass.states.get(entity(hass, "parcels")).state == "1"


async def test_logo(hass, hass_client_no_auth, aioclient_mock, tmp_path):
    hass.config.config_dir = str(tmp_path)
    await start(hass, data=False)
    client = await hass_client_no_auth()
    png = b"\x89PNG\r\n" + b"0" * 20
    aioclient_mock.get("https://raw.githubusercontent.com/ha-parcel-integrations/ha-dhl/main/custom_components/dhl/brand/icon.png", content=png)
    aioclient_mock.get("https://www.google.com/s2/favicons?sz=128&domain=temu.com", text="<html>")
    assert await (await client.get("/api/paketdienste/logo/dhl")).read() == png
    assert (await client.get("/api/paketdienste/logo/temu")).status == 404
    assert (await client.get("/api/paketdienste/logo/unbekannt")).status == 404


def test_imap_text():
    assert encode_folder("Versand Päckchen") == '"Versand P&AOQ-ckchen"'
    text = _criteria(datetime(2026, 12, 1).date(), 5)
    assert text.startswith("UID 5:* SINCE 01-Dec-2026 OR FROM") and text.count("OR ") == text.count("FROM ") - 1


@pytest.mark.parametrize(("provider", "step"), [("webde", "gmx"), ("icloud", "icloud"), ("tonline", "tonline"), ("ionos", "mail"), ("other", "mail")])
async def test_provider_steps(hass, provider, step):
    flow = hass.config_entries.flow
    r = await flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    r = await flow.async_configure(r["flow_id"], {"next_step_id": "provider"})
    r = await flow.async_configure(r["flow_id"], {"provider": provider})
    assert r["step_id"] == step
    assert (CONF_HOST in r["data_schema"].schema) is (provider == "other")
    data = {CONF_USERNAME: "a@example.com", CONF_PASSWORD: "geheim"}
    if provider == "other":
        data |= {CONF_HOST: "imap.example.com", CONF_PORT: 993}
    with patch(CHECK, return_value=([], "1", 0)), patch(FETCH, return_value=([], "1", 0)):
        r = await flow.async_configure(r["flow_id"], data)
        await hass.async_block_till_done()
    assert r["type"] == "create_entry"


async def test_reconfigure_adds_mail(hass):
    entry = await start(hass, data=False)
    r = await entry.start_reconfigure_flow(hass)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"provider": "gmail"})
    with patch(CHECK, return_value=([], "1", 0)), patch(FETCH, return_value=([], "1", 0)):
        r = await hass.config_entries.flow.async_configure(r["flow_id"], {CONF_USERNAME: "a@example.com", CONF_PASSWORD: "abcdefghijklmnop"})
        await hass.async_block_till_done()
    assert r["reason"] == "reconfigure_successful" and entry.data[CONF_MAIL][CONF_USERNAME] == "a@example.com"
