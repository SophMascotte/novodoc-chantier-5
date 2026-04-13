#!/usr/bin/env python3
"""
Duplicate detection script for medical document processing pipeline.

Computes SHA-256 hash of a document and checks against a local registry
to detect new documents, duplicates, or new versions.

Usage:
    python detect_duplicates.py document.pdf
    python detect_duplicates.py document.pdf --registry duplicates_registry.json
"""

import sys
import json
import hashlib
import argparse
from pathlib import Path
from datetime import datetime


DEFAULT_REGISTRY_PATH = Path(__file__).parent.parent / "duplicates_registry.json"


def compute_file_hash(file_path, algorithm='sha256'):
    """Compute SHA-256 hash of a file."""
    hash_obj = hashlib.new(algorithm)

    with open(file_path, 'rb') as f:
        # Read file in chunks to handle large files
        for chunk in iter(lambda: f.read(8192), b''):
            hash_obj.update(chunk)

    return hash_obj.hexdigest()


def load_registry(registry_path):
    """Load the duplicates registry JSON file."""
    if not registry_path.exists():
        # Create empty registry if it doesn't exist
        return {"documents": {}, "created_at": datetime.now().isoformat()}

    with open(registry_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_registry(registry, registry_path):
    """Save the duplicates registry to JSON file."""
    registry_path.parent.mkdir(parents=True, exist_ok=True)

    with open(registry_path, 'w', encoding='utf-8') as f:
        json.dump(registry, f, indent=2, ensure_ascii=False)


def detect_duplicate(file_path, registry):
    """
    Detect if a document is new, duplicate, or a new version.

    Returns:
        - 'new': Document not seen before
        - 'duplicate': Exact same file (same hash)
        - 'new_version': Different hash but similar filename
    """
    file_hash = compute_file_hash(file_path)
    filename = Path(file_path).name

    documents = registry.get("documents", {})

    # Check if this exact hash exists
    for stored_hash, stored_info in documents.items():
        if stored_hash == file_hash:
            return 'duplicate', {
                'hash': file_hash,
                'previous_path': stored_info.get('path'),
                'first_seen': stored_info.get('first_seen'),
                'last_seen': stored_info.get('last_seen')
            }

    # Check if filename exists (but with different hash) - indicates new version
    for stored_hash, stored_info in documents.items():
        if stored_info.get('filename') == filename:
            return 'new_version', {
                'hash': file_hash,
                'previous_hash': stored_hash,
                'filename': filename,
                'previous_path': stored_info.get('path'),
                'first_seen': stored_info.get('first_seen')
            }

    # This is a new document
    return 'new', {'hash': file_hash}


def update_registry(file_path, registry):
    """Update registry with new document information."""
    file_hash = compute_file_hash(file_path)
    filename = Path(file_path).name
    absolute_path = Path(file_path).resolve().as_posix()
    now = datetime.now().isoformat()

    documents = registry.setdefault("documents", {})

    if file_hash in documents:
        # Update last_seen for existing document
        documents[file_hash]['last_seen'] = now
    else:
        # Add new document
        documents[file_hash] = {
            'filename': filename,
            'path': absolute_path,
            'first_seen': now,
            'last_seen': now,
            'size': Path(file_path).stat().st_size
        }

    return registry


def print_results(status, details):
    """Print duplicate detection results."""
    print("\n" + "="*60)
    print("DUPLICATE DETECTION RESULTS")
    print("="*60)
    print(f"\nStatus: {status.upper()}")

    if status == 'new':
        print("\nThis is a new document not in the registry.")
        print(f"Hash: {details['hash']}")

    elif status == 'duplicate':
        print("\nDUPLICATE FOUND: This file has been seen before.")
        print(f"Hash: {details['hash']}")
        print(f"First seen: {details['first_seen']}")
        print(f"Last seen: {details['last_seen']}")
        if details.get('previous_path'):
            print(f"Previous location: {details['previous_path']}")

    elif status == 'new_version':
        print(f"\nNEW VERSION DETECTED: File '{details['filename']}' has been updated.")
        print(f"Current hash: {details['hash']}")
        print(f"Previous hash: {details['previous_hash']}")
        print(f"First seen: {details['first_seen']}")
        if details.get('previous_path'):
            print(f"Previous location: {details['previous_path']}")

    print("\n" + "="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Detect duplicate documents using SHA-256 hashing'
    )
    parser.add_argument(
        'file_path',
        help='Path to document file to check'
    )
    parser.add_argument(
        '--registry',
        type=str,
        default=str(DEFAULT_REGISTRY_PATH),
        help=f'Path to duplicates registry JSON file (default: {DEFAULT_REGISTRY_PATH})'
    )
    parser.add_argument(
        '--update',
        action='store_true',
        help='Update registry with this document'
    )

    args = parser.parse_args()

    try:
        # Validate file exists
        file_path = Path(args.file_path)
        if not file_path.exists():
            print(f"ERROR: File not found: {args.file_path}", file=sys.stderr)
            sys.exit(1)

        # Load registry
        registry_path = Path(args.registry)
        registry = load_registry(registry_path)

        # Detect status
        status, details = detect_duplicate(file_path, registry)

        # Print results
        print_results(status, details)

        # Update registry if requested
        if args.update:
            registry = update_registry(file_path, registry)
            save_registry(registry, registry_path)
            print(f"Registry updated: {registry_path}\n")

        # Exit with appropriate code
        # Return 0 for 'new', 1 for 'duplicate', 2 for 'new_version'
        exit_code = {'new': 0, 'duplicate': 1, 'new_version': 2}.get(status, 1)
        sys.exit(exit_code)

    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
