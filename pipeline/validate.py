"""Check storyboard.json against schema/storyboard.schema.json.

Uses the 'jsonschema' library when it is installed. If it is not, a small
built-in checker handles the parts of JSON Schema that our schema uses.
Run:  python -m pipeline.validate
"""
import json
import sys

from pipeline.common import SCHEMA, STORYBOARD


def _mini(schema, data, path="$"):
    errors = []
    types = {"object": dict, "array": list, "string": str, "number": (int, float),
             "integer": int, "boolean": bool}
    t = schema.get("type")
    if t:
        ok = isinstance(data, types[t])
        if t in ("integer", "number") and isinstance(data, bool):
            ok = False
        if not ok:
            return [f"{path}: expected {t}"]
    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: must be one of {schema['enum']}, got {data!r}")
    if t == "string" and len(data) < schema.get("minLength", 0):
        errors.append(f"{path}: text is too short")
    if t in ("integer", "number"):
        if "minimum" in schema and data < schema["minimum"]:
            errors.append(f"{path}: {data} is below minimum {schema['minimum']}")
        if "maximum" in schema and data > schema["maximum"]:
            errors.append(f"{path}: {data} is above maximum {schema['maximum']}")
    if t == "object":
        for key in schema.get("required", []):
            if key not in data:
                errors.append(f"{path}: missing required field '{key}'")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in data:
                if key not in props:
                    errors.append(f"{path}: unexpected field '{key}'")
        for key, sub in props.items():
            if key in data:
                errors += _mini(sub, data[key], f"{path}.{key}")
    if t == "array":
        if len(data) < schema.get("minItems", 0):
            errors.append(f"{path}: needs at least {schema['minItems']} items")
        if len(data) > schema.get("maxItems", 10**9):
            errors.append(f"{path}: needs at most {schema['maxItems']} items")
        if "items" in schema:
            for i, item in enumerate(data):
                errors += _mini(schema["items"], item, f"{path}[{i}]")
    return errors


def validate_storyboard(sb):
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    try:
        import jsonschema
        validator = jsonschema.Draft7Validator(schema)
        errors = [f"{'.'.join(str(p) for p in e.absolute_path) or '$'}: {e.message}"
                  for e in validator.iter_errors(sb)]
    except ImportError:
        errors = _mini(schema, sb)
    # Extra rules a schema cannot express:
    ids = [s["id"] for s in sb.get("shots", [])]
    if len(ids) != len(set(ids)):
        errors.append("shots: ids must be unique")
    for cue in sb.get("music_cues", []):
        for key in ("from_shot", "to_shot"):
            if cue.get(key) not in ids:
                errors.append(f"music_cues {cue.get('id')}: {key} '{cue.get(key)}' is not a shot id")
    return errors


def main():
    sb = json.loads(STORYBOARD.read_text(encoding="utf-8"))
    errors = validate_storyboard(sb)
    if errors:
        print("INVALID storyboard.json")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print(f"storyboard.json is valid ({len(sb['shots'])} shots).")


if __name__ == "__main__":
    main()
