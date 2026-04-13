#!/usr/bin/env python3
"""
PDF type detection script for medical document processing pipeline.

Analyzes a PDF to determine if it is natively generated (searchable text)
or a scanned image document.

Uses PyPDF2 to extract text and analyzes text quality:
- Text length > 50 characters
- Alphanumeric character ratio > 0.8

Returns: NATIVE or SCANNED with confidence details

Usage:
    python detect_pdf_type.py document.pdf
    python detect_pdf_type.py document.pdf --verbose
"""

import sys
import re
import argparse
from pathlib import Path

try:
    from PyPDF2 import PdfReader
except ImportError:
    print("ERROR: PyPDF2 library not installed", file=sys.stderr)
    print("Install it with: pip install PyPDF2", file=sys.stderr)
    sys.exit(1)


def extract_text_from_pdf(pdf_path):
    """Extract text from PDF file using PyPDF2."""
    try:
        reader = PdfReader(pdf_path)
        text = ""

        for page_num, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            except Exception as e:
                # Continue if a specific page fails
                pass

        return text
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {e}")


def count_alphanumeric_characters(text):
    """Count alphanumeric characters in text."""
    alphanumeric = re.findall(r'[a-zA-Z0-9]', text)
    return len(alphanumeric)


def calculate_alphanumeric_ratio(text):
    """Calculate ratio of alphanumeric to total characters."""
    if len(text) == 0:
        return 0.0

    alphanumeric_count = count_alphanumeric_characters(text)
    ratio = alphanumeric_count / len(text)
    return ratio


def detect_pdf_type(pdf_path, verbose=False):
    """
    Detect if PDF is native or scanned.

    Criteria:
    - Extracted text length > 50 characters: possible native
    - Alphanumeric character ratio > 0.8: strong native indicator
    - Otherwise: likely scanned

    Returns:
        tuple: (pdf_type, confidence_details)
    """
    # Extract text
    extracted_text = extract_text_from_pdf(pdf_path)

    # Calculate metrics
    text_length = len(extracted_text)
    alphanumeric_count = count_alphanumeric_characters(extracted_text)
    alphanumeric_ratio = calculate_alphanumeric_ratio(extracted_text)

    # Detailed analysis
    metrics = {
        'text_length': text_length,
        'alphanumeric_count': alphanumeric_count,
        'alphanumeric_ratio': round(alphanumeric_ratio, 4),
        'total_characters': len(extracted_text)
    }

    # Decision logic
    if text_length > 50 and alphanumeric_ratio > 0.8:
        pdf_type = 'NATIVE'
        confidence = 'HIGH'
    elif text_length > 50 and alphanumeric_ratio > 0.6:
        pdf_type = 'NATIVE'
        confidence = 'MEDIUM'
    elif text_length > 20:
        pdf_type = 'LIKELY_SCANNED'
        confidence = 'MEDIUM'
    else:
        pdf_type = 'SCANNED'
        confidence = 'HIGH'

    metrics['pdf_type'] = pdf_type
    metrics['confidence'] = confidence

    return pdf_type, metrics


def print_results(pdf_type, metrics, verbose=False):
    """Print detection results."""
    print("\n" + "="*60)
    print("PDF TYPE DETECTION RESULTS")
    print("="*60)

    print(f"\nType: {metrics['pdf_type']}")
    print(f"Confidence: {metrics['confidence']}")

    if verbose:
        print("\nDetailed Analysis:")
        print(f"  Text length: {metrics['text_length']} characters")
        print(f"  Alphanumeric characters: {metrics['alphanumeric_count']}")
        print(f"  Alphanumeric ratio: {metrics['alphanumeric_ratio']:.2%}")
        print(f"  Total characters (including whitespace): {metrics['total_characters']}")

        print("\nDetection Criteria:")
        print(f"  ✓ Text length > 50 chars: {metrics['text_length'] > 50}")
        print(f"  ✓ Alphanumeric ratio > 0.8: {metrics['alphanumeric_ratio'] > 0.8}")

    print("\n" + "="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Detect whether a PDF is natively generated or scanned'
    )
    parser.add_argument(
        'pdf_file',
        help='Path to PDF file to analyze'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show detailed analysis metrics'
    )

    args = parser.parse_args()

    try:
        # Validate file exists
        pdf_path = Path(args.pdf_file)
        if not pdf_path.exists():
            print(f"ERROR: File not found: {args.pdf_file}", file=sys.stderr)
            sys.exit(1)

        if pdf_path.suffix.lower() != '.pdf':
            print(f"WARNING: File does not have .pdf extension", file=sys.stderr)

        # Detect PDF type
        pdf_type, metrics = detect_pdf_type(pdf_path, verbose=args.verbose)

        # Print results
        print_results(pdf_type, metrics, verbose=args.verbose)

        # Exit with code indicating type
        # 0 for NATIVE, 1 for LIKELY_SCANNED, 2 for SCANNED
        exit_codes = {
            'NATIVE': 0,
            'LIKELY_SCANNED': 1,
            'SCANNED': 2
        }
        sys.exit(exit_codes.get(pdf_type, 2))

    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
