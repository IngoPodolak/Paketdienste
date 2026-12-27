"""Konstanten für Paketdienste."""

from __future__ import annotations

DOMAIN = "paketdienste"
VERSION = "0.1.10"
CARD_FILE = "paketdienste-card.js"
STATIC_URL = "/paketdienste_static"
LOGO_URL = "/api/paketdienste/logo"

CONF_PROVIDER = "provider"
CONF_FOLDER = "folder"
CONF_MAIL = "mail"

OPT_HANDOVER = "handover"
OPT_DAYS = "days"
OPT_DELIVERED_DAYS = "delivered_days"
OPT_INTERVAL = "interval"
DEFAULTS = {OPT_HANDOVER: True, OPT_DAYS: 21, OPT_DELIVERED_DAYS: 3, OPT_INTERVAL: 5}

# Wie lange zugestellte Pakete im Kalender bleiben.
HISTORY_DAYS = 180
# So viele Tage ohne jede Neuigkeit, dann gilt ein Paket als erledigt.
STALE_DAYS = 45
STALE_DAYS_SHOP = 90

REGISTERED = "registered"
IN_TRANSIT = "in_transit"
OUT_FOR_DELIVERY = "out_for_delivery"
AT_PICKUP = "at_pickup_point"
DELIVERED = "delivered"
RETURNING = "returning"
PROBLEM = "problem"
UNKNOWN = "unknown"

PROVIDERS = {
    "gmail": ("imap.gmail.com", 993),
    "gmx": ("imap.gmx.net", 993),
    "webde": ("imap.web.de", 993),
    "tonline": ("secureimap.t-online.de", 993),
    "icloud": ("imap.mail.me.com", 993),
    "ionos": ("imap.ionos.de", 993),
    "other": ("", 993),
}

# Slug: Name, Farbe, Punkt für Kalendertitel
CARRIERS: dict[str, tuple[str, str, str]] = {
    "amazon": ("Amazon", "#ff9d2e", "🟠"),
    "dhl": ("DHL", "#ffcc00", "🟡"),
    "dpd": ("DPD", "#ff4d63", "🔴"),
    "gls": ("GLS", "#7d92ff", "🔵"),
    "hermes": ("Hermes", "#2fb4ee", "🔵"),
    "ups": ("UPS", "#e0a83c", "🟤"),
    "fedex": ("FedEx", "#a77bff", "🟣"),
    "aliexpress": ("AliExpress", "#ff5a3c", "🔴"),
    "temu": ("Temu", "#fb7701", "🟠"),
    "banggood": ("Banggood", "#ff8a3d", "🟠"),
    "joybuy": ("Joybuy", "#ff4b4b", "🔴"),
}

# Domain der Dienst-Integration (ha-parcel-integrations) -> unser Slug
SOURCE_DOMAINS = {"amazon_orders": "amazon", "amazon_shipping": "amazon"}
SOURCE_BUCKETS = (
    "_outgoing_delivered_parcels",
    "_outgoing_parcels",
    "_delivered_parcels",
    "_incoming_parcels",
    "_awaiting_pickup",
)
# Dienste, denen eine Sendungsnummer übergeben werden kann.
HANDOVER_DOMAINS = {
    "dhl": "dhl",
    "gls": "gls",
    "hermes": "hermes",
    "ups": "ups",
    "fedex": "fedex",
}
