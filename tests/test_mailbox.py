"""Postfach gegen einen kleinen IMAP-Server über TLS."""
from datetime import date
import re
import socketserver
import ssl
import subprocess
import threading

import pytest

from custom_components.paketdienste.mailbox import (
    MailAppPasswordError, MailAuthError, MailConfig, MailDisabledError, MailFolderError, _auth_error, clean_password, fetch,
)

from .conftest import mail
from .test_mails import CASES

BY = {c[0]: c[1] for c in CASES}


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.say("* OK bereit")
        while line := self.rfile.readline().decode().strip():
            tag, _, command = line.partition(" ")
            self.server.log.append(command)
            name = command.split()[0].upper()
            if name == "CAPABILITY":
                self.say("* CAPABILITY IMAP4rev1")
            elif name == "LOGIN" and '"richtig"' not in command:
                self.say(f"{tag} NO [AUTHENTICATIONFAILED] Invalid credentials")
                continue
            elif name == "EXAMINE":
                if "INBOX" not in command:
                    self.say(f"{tag} NO unknown mailbox")
                    continue
                self.say("* 2 EXISTS")
                self.say("* OK [UIDVALIDITY 77] ok")
            elif command.startswith("UID SEARCH"):
                first = int((re.search(r"UID (\d+):\*", command) or [0, 1])[1])
                hits = [u for u in self.server.mails if u >= first] or [max(self.server.mails)]
                self.say("* SEARCH " + " ".join(map(str, hits)))
            elif command.startswith("UID FETCH"):
                for uid in map(int, command.split()[2].split(",")):
                    raw = self.server.mails[uid]
                    self.wfile.write(f"* 1 FETCH (UID {uid} BODY[] {{{len(raw)}}}\r\n".encode() + raw + b")\r\n")
            elif name == "LOGOUT":
                self.say("* BYE")
                self.say(f"{tag} OK")
                return
            self.say(f"{tag} OK fertig")

    def say(self, text):
        self.wfile.write(text.encode() + b"\r\n")


@pytest.fixture
def server(tmp_path, socket_enabled):
    cert, key = tmp_path / "c.pem", tmp_path / "k.pem"
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-subj", "/CN=localhost",
         "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", key, "-out", cert], check=True, capture_output=True)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert, key)

    class Server(socketserver.ThreadingTCPServer):
        allow_reuse_address = daemon_threads = True

    srv = Server(("127.0.0.1", 0), Handler)
    srv.socket = context.wrap_socket(srv.socket, server_side=True)
    srv.log = []
    srv.mails = {5: mail(*BY["dhl_heute"]).as_bytes(), 8: mail(*BY["gls_abholen"]).as_bytes()}
    srv.client = ssl.create_default_context(cafile=str(cert))
    thread = threading.Thread(target=srv.serve_forever)
    thread.start()
    yield srv
    srv.shutdown()
    srv.server_close()
    thread.join()


def test_fetch(server):
    config = MailConfig("127.0.0.1", server.server_address[1], "a@example.com", "richtig")
    mails, validity, last = fetch(config, server.client, date(2026, 12, 1))
    assert (len(mails), validity, last) == (2, "77", 8)
    assert "GLS" in str(mails[1]["Subject"])
    # Nichts Neues: der Server nennt trotzdem die letzte Mail, sie zählt aber nicht.
    assert fetch(config, server.client, date(2026, 12, 1), "77", 8) == ([], "77", 8)
    # Postfach neu aufgebaut: von vorn lesen.
    assert len(fetch(config, server.client, date(2026, 12, 1), "alt", 8)[0]) == 2
    log = "\n".join(server.log)
    assert "EXAMINE" in log and "SELECT" not in log and "BODY[]" not in log and "BODY.PEEK[]" in log


def test_errors(server):
    port = server.server_address[1]
    with pytest.raises(MailAuthError):
        fetch(MailConfig("127.0.0.1", port, "a", "falsch"), server.client, date(2026, 12, 1), check_only=True)
    with pytest.raises(MailFolderError):
        fetch(MailConfig("127.0.0.1", port, "a", "richtig", "Pakete"), server.client, date(2026, 12, 1), check_only=True)


def test_reasons():
    assert isinstance(_auth_error(Exception("[ALERT] Application-specific password required: https://support.google.com/")), MailAppPasswordError)
    assert isinstance(_auth_error(Exception("[ALERT] Your account is not enabled for IMAP use.")), MailDisabledError)
    assert type(_auth_error(Exception("[AUTHENTICATIONFAILED] Invalid credentials (Failure)"))) is MailAuthError
    assert clean_password("imap.gmail.com", " abcd\u00a0efgh\u200b ijkl mnop\n") == "abcdefghijklmnop"
    assert clean_password("imap.gmx.net", "mit leer ") == "mit leer"
