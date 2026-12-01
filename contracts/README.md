# Data Contracts (ODCS v3.2.0)

Data contracts for the intralogistics data platform, following the
[Open Data Contract Standard v3.2.0](https://github.com/bitol-io/open-data-contract-standard).
They are managed in the **TGW Data Manager** (data contracts per ODCS 3.2.0, data products per ODPS 1.1.0, versioning per SemVer 2.0.0).

Reference for all flows: `architektur/export/Cloud-Data-Platform-Architecture.vsdx`.
Placeholder names (hosts, teams, `site1`) must be replaced with real values.

| File | Describes | Server type |
|---|---|---|
| `ot-telemetry-mqtt.odcs.yaml` | Curated telemetry topics (`platform/...`) published by Crosser OT on the EMQX OT edge gateway and bridged to the cloud broker | `custom` (MQTT) |
| `ot-alarm-mqtt.odcs.yaml` | Curated alarm and state-change topics, same path | `custom` (MQTT) |
| `ot-telemetry-bronze.odcs.yaml` | Bronze table, filled by Crosser Ingest via Zerobus (dbt source) | `databricks` |
| `ot-telemetry-silver.odcs.yaml` | Silver table (deduplicated, dbt incremental) and asset master data | `databricks` |

## Path (target with atvise)

1. PLC, energy meter and embedded controller → **OPC UA** → atvise SCADA
2. atvise connect X → **MQTT** → EMQX edge gateway OT (UNS broker, raw topics `uns/...`)
3. Crosser OT subscribes to `uns/...`, maps to the contract, sets `event_id`, publishes `platform/...` back to EMQX OT
4. EMQX OT → **sMQTT (TLS), outbound only** → cloud MQTT broker (EMQX on Azure VM)
5. Crosser Ingest → **Zerobus** → Bronze → dbt → Silver → Gold. Only Gold is exposed.

In the current state (without atvise), Crosser OT collects directly from the devices; steps 3 to 5 are the same.

## Conventions

- **One contract per data product and layer.** Payloads and tables have their own contracts and reference each other via `authoritativeDefinitions`.
- **Topics follow ISA-95:** `platform/{site}/{area}/{line}/{asset}/{datapoint}`. ODCS has no MQTT server type, so MQTT is described as `type: custom` with topic pattern, QoS and retain in `customProperties`.
- **Required fields in every message:** `event_id` (deterministic, set by Crosser OT), `schema_version`, `source_ts` (OPC UA source timestamp, UTC).
- **Typed values:** `value_type` plus exactly one of `value_num`, `value_bool`, `value_str`, so the Delta table stays typed.
- **Quality rules** live in the contract: as text (payloads) and as SQL or library metrics (tables).
- **Versioning:** SemVer 2.0.0 in `version`. A breaking change (removing a field, changing a type) means a new major version and new topics or tables.

## Validate

```bash
pip install pyyaml jsonschema
python validate.py            # downloads the official schema v3.2.0
python validate.py --schema odcs-json-schema-v3.2.0.json   # offline
```
