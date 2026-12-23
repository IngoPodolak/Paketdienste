"""Postfach lesen: nur lesend, nur Mails bekannter Absender."""

from __future__ import annotations

import base64
from dataclasses import dataclass
from datetime import date
from email import message_from_bytes, policy
from email.message import EmailMessage
import imaplib
import re
import ssl

from .parsers import SENDERS

BATCH = 20
LIMIT = 400
_MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


class MailError(Exception):
    """Postfach nicht erreichbar."""


class MailAuthError(MailError):
    """Anmeldung abgelehnt."""


class MailFolderError(MailError):
    """Ordner gibt es nicht."""


@dataclass
class MailConfig:
    """Zugang zum Postfach."""

    host: str
    port: int
    username: str
    password: str
    folder: str = "INBOX"


def encode_folder(name: str) -> str:
    """Ordnername in IMAP-Schreibweise (modifiziertes UTF-7)."""
    out: list[str] = []
    buffer = ""

    def flush() -> None:
        nonlocal buffer
        if buffer:
            raw = base64.b64encode(buffer.encode("utf-16-be")).decode().rstrip("=")
            out.append("&" + raw.replace("/", ",") + "-")
            buffer = ""

    for char in name:
        if 0x20 <= ord(char) <= 0x7E:
            flush()
            out.append("&-" if char == "&" else char)
        else:
            buffer += char
    flush()
    return '"' + "".join(out).replace("\\", "\\\\").replace('"', '\\"') + '"'


def _criteria(since: date, first_uid: int) -> str:
    domains = list(SENDERS)
    senders = f'FROM "{domains[-1]}"'
    for domain in reversed(domains[:-1]):
        senders = f'OR FROM "{domain}" {senders}'
    text = f"SINCE {since.day:02d}-{_MONTHS[since.month - 1]}-{since.year} {senders}"
    return f"UID {first_uid}:* {text}" if first_uid > 1 else text


def fetch(
    config: MailConfig,
    context: ssl.SSLContext,
    since: date,
    uidvalidity: str | None = None,
    last_uid: int = 0,
    check_only: bool = False,
) -> tuple[list[EmailMessage], str, int]:
    """Neue Mails holen. Läuft im Executor, ändert im Postfach nichts."""
    try:
        client = imaplib.IMAP4_SSL(config.host, config.port, ssl_context=context, timeout=30)
    except (OSError, imaplib.IMAP4.error) as err:
        raise MailError(f"Keine Verbindung zu {config.host}") from err
    try:
        try:
            client.login(config.username, config.password)
        except UnicodeEncodeError as err:
            raise MailAuthError("Passwort enthält nicht unterstützte Zeichen") from err
        except imaplib.IMAP4.abort as err:
            raise MailError("Verbindung bei der Anmeldung abgebrochen") from err
        except imaplib.IMAP4.error as err:
            raise MailAuthError("Anmeldung abgelehnt") from err
        # readonly=True öffnet mit EXAMINE: Mails bleiben ungelesen.
        status, _ = client.select(encode_folder(config.folder), readonly=True)
        if status != "OK":
            raise MailFolderError(config.folder)
        validity = (client.response("UIDVALIDITY")[1] or [b""])[0] or b""
        current = validity.decode()
        if check_only:
            return [], current, 0
        if current != uidvalidity:
            last_uid = 0
        status, data = client.uid("SEARCH", _criteria(since, last_uid + 1))
        if status != "OK":
            raise MailError("Suche im Postfach fehlgeschlagen")
        # "n:*" liefert immer mindestens die letzte Mail, auch wenn sie alt ist.
        uids = sorted(u for u in map(int, (data[0] or b"").split()) if u > last_uid)[-LIMIT:]
        mails: list[EmailMessage] = []
        for start in range(0, len(uids), BATCH):
            chunk = ",".join(map(str, uids[start : start + BATCH]))
            status, parts = client.uid("FETCH", chunk, "(BODY.PEEK[])")
            if status != "OK":
                raise MailError("Mails konnten nicht geladen werden")
            for part in parts:
                if isinstance(part, tuple):
                    mails.append(message_from_bytes(part[1], policy=policy.default))
        return mails, current, max([last_uid, *uids])
    except (OSError, imaplib.IMAP4.error) as err:
        raise MailError(re.sub(r"\s+", " ", str(err))[:150]) from err
    finally:
        try:
            client.logout()
        except (OSError, imaplib.IMAP4.error):
            pass
