# DoorLine Snap Integration for Home Assistant

[![GitHub release](https://img.shields.io/github/release/Telegartner-Elektronik/doorlinesnap-ha?include_prereleases=&sort=semver&color=blue)](https://github.com/Telegartner-Elektronik/doorlinesnap-ha/releases/)
[![issues - doorlinesnap hacs](https://img.shields.io/github/issues/Telegartner-Elektronik/doorlinesnap-ha)](https://github.com/Telegartner-Elektronik/doorlinesnap-ha/issues)
[![GH-code-size](https://img.shields.io/github/languages/code-size/Telegartner-Elektronik/doorlinesnap-ha?color=red)](https://github.com/Telegartner-Elektronik/doorlinesnap-ha)
[![GH-last-commit](https://img.shields.io/github/last-commit/Telegartner-Elektronik/doorlinesnap-ha?style=flat-square)](https://github.com/Telegartner-Elektronik/doorlinesnap-ha/commits/main)
[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)


## Installation

### HACS installation

Die schnellste Möglichkeit diese Integration aus [HACS](https://github.com/hacs/integration) zu installieren:

[![Add to HACS via My Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Telegartner-Elektronik&repository=doorlinesnap-ha&category=Integration)

1. Klicke oben, um es als benutzerdefiniertes Repository über HACS zu installieren.
2. Home Assistant neustarten
3. Nach dem Neustart über `+ Integration hinzufügen` → `DoorLine Snap` hinzufügen.

### Manuelle Installation

- [Integration](https://github.com/Telegartner-Elektronik/doorlinesnap-ha) via [HACS](https://github.com/hacs/integration) installieren
- HACS im Home Assistant öffnen
- Zum Dreipunkt-Menü navigieren und Benutzerdefinierte Repositories öffnen
- Unter Repository folgenden Link einfügen: https://github.com/Telegartner-Elektronik/doorlinesnap-ha und als Typ Integration auswählen. Abschließend den Eintrag mit Hinzufügen bestätigen und warten bis die `DoorLine Snap` über dem Repository-Eintrag erscheint.
- Das Menü Benutzerdefinierte Repositories mit X schließen und in HACS nach `DoorLine Snap` suchen. Nach Auswählen der `DoorLine Snap` zu Herunterladen navigieren und die `DoorLine Snap` Integration herunterladen.
- Home Assistant neustarten
- Nach dem Neustart über `+ Integration hinzufügen` → `DoorLine Snap` hinzufügen.

## DISCLAIMER

Neueste Firmware wird vorausgesetzt. [Download neueste Firmware](https://docs.tegae.de/doorline/doorline-snap-cam/firmware/)

## Aktueller Stand

### Verfügbare Geräte

<details><summary> DoorLine Snap <i>(Sensoren: 13, Steuerelemente: 8)</i> </summary>
<p>


*Sensoren*

- Kamera (Ausschnitt)
- Kamera (Vollbild)
- Klingel 1 Zähler
- Klingel 2 Zähler
- Klingeltaste 1
- Klingeltaste 2
- Schalteingang 1
- System Uptime
- Umgebungshelligkeit
- Verbindung
- WLAN Signal
- Zeit seit Klingel 1
- Zeit seit Klingel 2

*Steuerelemente*

- Buzzer: Doppel 
- Buzzer: Dreifach
- Buzzer: Extralang
- Buzzer: Kurz 
- Buzzer: Lang
- Buzzer: Normal 
- Relais 1 
- Relais 2 

</p></details>

<details><summary> DoorLine Cam <i>(Comming Soon!)</i> </summary>
<p>


*Sensoren*

- Derzeit kann die `DoorLine Cam` als `DoorLine Snap` hinzugefügt werden. Es sind allerdings nicht alle Sensoren der `DoorLine Snap` in der `DoorLine Cam` vorhanden

*Steuerelemente*

- Derzeit kann die `DoorLine Cam` als `DoorLine Snap` hinzugefügt werden. Es sind allerdings nicht alle Steuerelemente der `DoorLine Snap` in der `DoorLine Cam` vorhanden

</p></details>
