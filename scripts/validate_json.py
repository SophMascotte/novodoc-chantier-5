#!/usr/bin/env python3
"""
JSON validation script for medical document processing pipeline.

Validates a JSON file against its corresponding schema and performs
additional checks for raw_text_excerpt and schema_version.

Usage:
    python validate_json.py output.json bilan_biologique
    python validate_json.py output.json compte_rendu_medecin
"""

import sys
import json
import argparse
from pathlib import Path
from jsonschema import validate, ValidationError, SchemaError


# Map document types to schema filenames
DOCUMENT_SCHEMAS = {
    'bilan_biologique': 'bilan_biologique.schema.json',
    'compte_rendu_medecin': 'compte_rendu_medecin.schema.json',
    'ordonnance': 'ordonnance.schema.json',
    'compte_rendu_imagerie': 'compte_rendu_imagerie.schema.json',
    'courrier_specialiste': 'courrier_specialiste.schema.json',
    'questionnaire': 'questionnaire.schema.json',
}

REQUIRED_SCHEMA_VERSION = "1.1"


def load_schema(schema_type):
    """Load JSON schema from schemas directory."""
    if schema_type not in DOCUMENT_SCHEMAS:
        raise ValueError(
            f"Unknown schema type: {schema_type}\n"
            f"Available types: {', '.join(DOCUMENT_SCHEMAS.keys())}"
        )

    schema_filename = DOCUMENT_SCHEMAS[schema_type]
    schema_path = Path(__file__).parent.parent / "schemas" / schema_filename

    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")

    with open(schema_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_json_document(json_path):
    """Load JSON document to validate."""
    json_file = Path(json_path)

    if not json_file.exists():
        raise FileNotFoundError(f"JSON file not found: {json_path}")

    with open(json_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def validate_document(json_data, schema):
    """Validate JSON data against schema."""
    try:
        validate(instance=json_data, schema=schema)
        return True, "Schema validation passed"
    except ValidationError as e:
        return False, f"Schema validation failed: {e.message}"
    except SchemaError as e:
        return False, f"Schema error: {e.message}"


def check_raw_text_excerpt(json_data):
    """Check that raw_text_excerpt is present and not empty."""
    if 'raw_text_excerpt' not in json_data:
        return False, "Missing required field: raw_text_excerpt"

    excerpt = json_data.get('raw_text_excerpt', '')
    if not isinstance(excerpt, str) or not excerpt.strip():
        return False, "raw_text_excerpt is empty or not a string"

    return True, f"raw_text_excerpt present ({len(excerpt)} characters)"


def check_schema_version(json_data):
    """Check that schema_version matches expected version."""
    if 'schema_version' not in json_data:
        return False, "Missing required field: schema_version"

    version = json_data.get('schema_version', '')
    if version != REQUIRED_SCHEMA_VERSION:
        return False, f"Incorrect schema_version: {version} (expected {REQUIRED_SCHEMA_VERSION})"

    return True, f"schema_version correct: {version}"


def print_results(results):
    """Print validation results in a formatted way."""
    print("\n" + "="*60)
    print("VALIDATION RESULTS")
    print("="*60)

    all_passed = True
    for check_name, passed, message in results:
        status = "PASS" if passed else "FAIL"
        symbol = "[✓]" if passed else "[✗]"
        print(f"\n{symbol} {check_name}: {status}")
        print(f"   {message}")
        if not passed:
            all_passed = False

    print("\n" + "="*60)
    overall = "PASS" if all_passed else "FAIL"
    print(f"OVERALL: {overall}")
    print("="*60 + "\n")

    return all_passed


def main():
    parser = argparse.ArgumentParser(
        description='Validate JSON document against medical document schema'
    )
    parser.add_argument(
        'json_file',
        help='Path to JSON file to validate'
    )
    parser.add_argument(
        'schema_type',
        nargs='?',
        help=f'Schema type ({", ".join(DOCUMENT_SCHEMAS.keys())}). '
             'If omitted, inferred from JSON "type" field.'
    )

    args = parser.parse_args()

    try:
        # Load JSON document
        json_data = load_json_document(args.json_file)

        # Determine schema type
        if args.schema_type:
            schema_type = args.schema_type
        else:
            schema_type = json_data.get('type')
            if not schema_type:
                print("ERROR: Could not determine schema type from JSON 'type' field")
                print("Please provide schema type as second argument")
                sys.exit(1)

        # Load schema
        schema = load_schema(schema_type)

        # Run validation checks
        results = []

        # Check 1: Schema validation
        passed, msg = validate_document(json_data, schema)
        results.append(("Schema Validation", passed, msg))

        # Check 2: raw_text_excerpt
        passed, msg = check_raw_text_excerpt(json_data)
        results.append(("raw_text_excerpt Check", passed, msg))

        # Check 3: schema_version
        passed, msg = check_schema_version(json_data)
        results.append(("schema_version Check", passed, msg))

        # Print results
        all_passed = print_results(results)

        sys.exit(0 if all_passed else 1)

    except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
