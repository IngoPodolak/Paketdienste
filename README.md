# Paketdienste

Alle Lieferungen in Home Assistant an einem Ort: Wer kommt heute, wann ungefähr, wie viele Stopps noch. Pakete erscheinen von selbst, ohne Sendungsnummern abzutippen.

![Kachel, Wochenkalender und Pop-up](docs/images/karte.png)

## Woher die Daten kommen

1. **Versandmails.** Die Integration liest ein Postfach per IMAP. Erkannt werden Amazon, DHL, DPD, GLS, Hermes, UPS, FedEx, AliExpress, Temu, Banggood und Joybuy (deutsche Mails).
2. **Dienst-Integrationen** aus der Familie [ha-parcel-integrations](https://ha-parcel-integrations.github.io/), wenn sie installiert sind. Sie liefern Live-Daten wie Stopps und die Position des Fahrers.
3. **Von Hand** eingetragene Sendungsnummern, wenn du willst.

Dasselbe Paket aus mehreren Quellen wird nur einmal gezählt.

| Dienst | Aus der Mail | Zusätzlich mit Dienst-Integration |
|---|---|---|
| Amazon | Artikel, Tag, Zeitfenster am Zustelltag, Abholfrist | Stopps und Fahrer (nur Amazons eigene Fahrer) |
| DHL | Tag, Zeitfenster am Zustelltag | Stopps und Fahrer |
| DPD | Zeitfenster am Zustelltag | Status |
| GLS | ungefährer Tag, Paketshop, Abholfrist | Stopps und Fahrer |
| Hermes | Tag und Zeitfenster | laufend aktueller Status |
| UPS | Tag und Zeitfenster | laufend aktueller Status |
| FedEx | Übergabe an Hermes, Zustellung | Status (eigener API-Schlüssel nötig) |
| AliExpress, Temu | Artikel oder Bestellung, Sendungsnummer | über den Paketdienst, der ausliefert |
| Banggood | Artikel, voraussichtliche Ankunft | – |
| Joybuy | Tag und Zeitfenster | – |

## Installieren

1. Im Marketplace dieses Repo als eigenes Repository hinzufügen (Kategorie Integration) und installieren. Danach Home Assistant neu starten.
2. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Paketdienste.**
3. Postfach eintragen oder ohne Postfach fortfahren.

### Postfach

Das Postfach wird nur zum Lesen geöffnet: Mails bleiben ungelesen, nichts wird verschoben oder gelöscht. Geladen werden nur Mails der oben genannten Absender. Technisch erlaubt ein Mail-Passwort aber Zugriff auf das ganze Postfach, und Home Assistant speichert es. Wer das nicht möchte, legt ein eigenes Postfach an und leitet die Versandmails per Regel dorthin weiter.

Der Einrichtungsdialog zeigt für jeden Anbieter eine eigene Anleitung.

**Gmail** verlangt ein App-Passwort, das normale Google-Passwort funktioniert nicht:

1. [2-Faktor-Authentifizierung](https://myaccount.google.com/signinoptions/two-step-verification) einschalten.
2. Unter [App-Passwörter](https://myaccount.google.com/apppasswords) eines mit dem Namen „Paketdienste“ erstellen.
3. Die 16 Buchstaben im Dialog einfügen. Als Ordner geht auch der Name eines Labels.

Wird das Google-Passwort geändert, löscht Google die App-Passwörter. Home Assistant bittet dann um ein neues.

- **iCloud:** app-spezifisches Passwort im Apple-Account anlegen.
- **GMX, WEB.DE:** POP3/IMAP in den Mail-Einstellungen erlauben. Mit 2-Faktor-Authentifizierung ist ein anwendungsspezifisches Passwort nötig.
- **T-Online:** eigenes Passwort für E-Mail-Programme festlegen.
- **Outlook.com** nimmt für IMAP kein Passwort mehr an. Hier hilft nur das Weiterleiten an ein anderes Postfach.

Abholcodes werden nicht übernommen, und Links aus Mails werden nie verwendet. Die Karte baut Links zur Sendungsverfolgung selbst.

### Dienst-Integrationen

Lohnend sind **Amazon** und **DHL** mit Anmeldung, dazu **Hermes** und **UPS** ohne Konto. Erkannte Nummern reicht Paketdienste automatisch weiter (abschaltbar in den Optionen) und räumt sie nach der Zustellung wieder auf. Für die Karte mit dem Fahrer in den Optionen von Amazon, DHL und GLS die Live-Verfolgung einschalten.

#### DHL-Konto anmelden

DHL leitet am Ende der Anmeldung auf eine Adresse um, die mit `dhllogin://` beginnt und die kein Browser öffnen kann. Genau diese Adresse braucht Home Assistant. In Chrome oder Edge am Computer:

1. In der DHL-Einrichtung „Konto“ und Deutschland wählen und den Link kopieren.
2. Einen leeren Tab öffnen, `F12` drücken, **Netzwerk** (Network) wählen und **Protokoll beibehalten** (Preserve log) einschalten.
3. Den Link in diesem Tab öffnen und bei DHL anmelden. Die Seite bleibt danach leer, das ist richtig so. Die Adresse in der Adresszeile ist nicht die gesuchte.
4. Im Netzwerk-Tab nach `dhllogin` filtern, den Eintrag anklicken und die **Anfrage-URL** (Request URL) vollständig kopieren.
5. Zügig in Home Assistant einfügen, sie gilt nur kurz und nur einmal.

Für Firefox und Safari gibt es eine [ausführliche Anleitung](https://github.com/ha-parcel-integrations/ha-dhl/blob/main/docs/finding-the-redirect-url.md) (englisch).

## Karte

Die Karte ist nach der Installation sofort verfügbar.

```yaml
type: custom:paketdienste-card
mode: tile            # tile, popup oder calendar
navigation_path: "#Pakete"
```

- `tile`: Kachel mit Logos, Fortschritt, Zeitfenster und Stopps. Ohne `navigation_path` öffnet sie ein eigenes Fenster.
- `popup`: der ganze Inhalt, zum Beispiel für ein Bubble-Card-Pop-up:

```yaml
type: custom:bubble-card
card_type: pop-up
hash: "#Pakete"
name: Pakete
icon: mdi:package-variant-closed
cards:
  - type: custom:paketdienste-card
    mode: popup
```

- `calendar`: die nächsten sieben Tage mit den Logos der Dienste.

Die Akzentfarbe lässt sich im Theme mit `paketdienste-color` ändern.

## Entitäten

- **Unterwegs**, **Heute**, **Abholbereit**: Anzahl der Pakete. Alle Einzelheiten stehen im Attribut `parcels` von *Unterwegs*.
- **Nächste Lieferung**: Beginn des nächsten Zeitfensters.
- **Stopps bis zur Lieferung**
- **Kalender Pakete**: jede Lieferung als Termin, zugestellte bleiben ein halbes Jahr. Kalender in Home Assistant können keine Bilder zeigen, deshalb steht vor jedem Titel ein Punkt in der Farbe des Dienstes.

## Automationen

Bei jedem Statuswechsel kommt das Ereignis `paketdienste_status_changed`:

```yaml
triggers:
  - trigger: event
    event_type: paketdienste_status_changed
    event_data:
      new_status: out_for_delivery
actions:
  - action: notify.notify
    data:
      message: "{{ trigger.event.data.carrier_name }} bringt heute: {{ trigger.event.data.title }}"
```

Status: `registered`, `in_transit`, `out_for_delivery`, `at_pickup_point`, `delivered`, `returning`, `problem`.

Aktionen: `add_parcel`, `rename_parcel`, `mark_delivered`, `remove_parcel`, `refresh`.

## Gut zu wissen

- Ändert ein Dienst seine Mails, kann eine Erkennung ausfallen, bis sie angepasst ist. Melde das gern als Issue, bitte ohne persönliche Daten.
- Bleibt die Zustellmail aus, verschwindet ein Paket nach fünf Tagen.
- Logos liegen nicht in diesem Repo. Sie kommen aus der installierten Dienst-Integration oder werden einmalig geladen: für Paketdienste von GitHub, für Shops über den Symboldienst von Google.

Inoffizielles Projekt, mit keinem der genannten Unternehmen verbunden. Namen und Logos gehören ihren Inhabern.
