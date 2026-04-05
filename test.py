"""
Test script: runs OCR on constituency_10_1 (3 pages) and prints what would be written to CSV.
Does NOT modify any CSV file.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from main import group_images, ocr_group, build_result_map

load_dotenv()

IMAGE_DIR = Path("final_data/images")
TEST_PREFIX = "constituency_10_1"


def main() -> None:
    groups = group_images(IMAGE_DIR)

    if TEST_PREFIX not in groups:
        print(f"ERROR: No images found for prefix '{TEST_PREFIX}'")
        return

    pages = groups[TEST_PREFIX]
    print(f"Testing '{TEST_PREFIX}' with {len(pages)} page(s):")
    for p in pages:
        print(f"  {p.name}")

    print("\nCalling Gemini...")
    extraction = ocr_group(pages)

    print(f"\nhas_table: {extraction.has_table}")
    print(f"candidates extracted: {len(extraction.candidates)}")

    if extraction.has_table:
        print("\nExtracted candidates:")
        for c in extraction.candidates:
            print(f"  candidate {c.candidate_number:>3}: {c.votes} votes")

        result_map = build_result_map(TEST_PREFIX, extraction)
        print(f"\nCSV rows that would be updated ({len(result_map)}):")
        for csv_id, votes in sorted(result_map.items()):
            print(f"  {csv_id} → {votes}")
    else:
        print("No vote table found in this document.")


if __name__ == "__main__":
    main()
