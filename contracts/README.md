# Data Contracts (ODCS v3.2.0)

Data Contracts für die Intralogistik-Datenplattform nach dem
[Open Data Contract Standard v3.2.0](https://github.com/bitol-io/open-data-contract-standard).
Beispielhafte Namen (Hosts, Teams, `firma/werk1`) sind durch eure echten Werte zu ersetzen.

| Datei | Beschreibt | Server-Typ |
|---|---|---|
| `ot-telemetry-mqtt.odcs.yaml` | Telemetrie-Payload im UNS (atvise → Broker → Crosser → EMQX) | `custom` (MQTT) |
| `ot-alarm-mqtt.odcs.yaml` | Alarm- und Zustands-Events im UNS | `custom` (MQTT) |
| `ot-telemetry-bronze.odcs.yaml` | Bronze-Tabelle, befüllt per Zerobus | `databricks` |
| `ot-telemetry-silver.odcs.yaml` | Silver-Tabelle (dedupliziert) und Asset-Stammdaten | `databricks` |

## Konventionen

- **Ein Contract pro Datenprodukt und Schicht.** Payload und Tabelle haben eigene Contracts und verweisen über `authoritativeDefinitions` aufeinander.
- **Topics nach ISA-95:** `{enterprise}/{site}/{area}/{line}/{asset}/{datapoint}`. ODCS kennt keinen MQTT-Servertyp, deshalb steht MQTT als `type: custom` mit Topic-Muster, QoS und Retain in `customProperties`.
- **Pflichtfelder jeder Nachricht:** `event_id` (deterministisch, von Crosser), `schema_version`, `source_ts` (OPC-UA-SourceTimestamp, UTC).
- **Typisierte Werte:** `value_type` plus genau eines von `value_num`, `value_bool`, `value_str`. So wird die Delta-Tabelle sauber typisiert.
- **Qualitätsregeln** stehen im Contract: als Text (Payload) bzw. als SQL bzw. Bibliotheksmetrik (Tabellen). Sie lassen sich in Databricks oder mit dem Data Contract CLI ausführen.
- **Versionierung:** SemVer in `version`. Breaking Change, also ein Feld entfernen oder einen Typ ändern, bedeutet eine neue Major-Version und neue Topics bzw. Tabellen.

## Validieren

```bash
pip install pyyaml jsonschema
python validate.py            # lädt das offizielle Schema v3.2.0
python validate.py --schema odcs-json-schema-v3.2.0.json   # offline
```
