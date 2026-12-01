"""Validiert alle *.odcs.yaml in diesem Ordner gegen das ODCS-JSON-Schema v3.2.0.

Aufruf:  python validate.py [--schema pfad/zum/odcs-json-schema-v3.2.0.json]
Ohne --schema wird das Schema aus dem offiziellen Bitol-Repository geladen.
Benötigt: pip install pyyaml jsonschema
"""
import argparse, json, pathlib, sys, urllib.request

import yaml
from jsonschema import Draft202012Validator

SCHEMA_URL = ("https://raw.githubusercontent.com/bitol-io/open-data-contract-standard/"
              "main/schema/odcs-json-schema-v3.2.0.json")


def load_schema(path):
    if path:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    with urllib.request.urlopen(SCHEMA_URL, timeout=30) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--schema")
    args = ap.parse_args()
    validator = Draft202012Validator(load_schema(args.schema))
    here = pathlib.Path(__file__).parent
    failed = 0
    for f in sorted(here.glob("*.odcs.yaml")):
        doc = yaml.safe_load(f.read_text(encoding="utf-8"))
        errors = sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path))
        if errors:
            failed += 1
            print(f"FEHLER  {f.name}")
            for e in errors:
                print("   ", "/".join(map(str, e.absolute_path)) or "<root>", "-", e.message[:200])
        else:
            print(f"OK      {f.name}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
