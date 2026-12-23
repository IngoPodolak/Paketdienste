from email.message import EmailMessage
from email.utils import format_datetime
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

TZ = ZoneInfo("Europe/Berlin")


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


def mail(sender, subject, body, when="2026-12-16T10:00", links=()):
    """Mail mit HTML-Text; '/' trennt Zeilen. Alle Angaben sind erfunden."""
    msg = EmailMessage()
    msg["From"] = f"Test <{sender}>"
    msg["Subject"] = subject
    msg["Date"] = format_datetime(datetime.fromisoformat(when).replace(tzinfo=TZ))
    html = "".join(f"<div>{x.strip()}</div>" for x in body.split(" / "))
    html += "".join(f'<a href="{x}">Link</a>' for x in links)
    msg.set_content(f"<html><head><style>x</style></head><body>{html}</body></html>", subtype="html")
    return msg
