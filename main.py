import csv
import os
import re
from collections import defaultdict
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompt import PROMPT
from schema import VoteExtraction

load_dotenv()

IMAGE_DIR = Path("final_data/images")
TEMPLATE_CSV = Path("final_data/submission_template_v4.csv")
OUTPUT_CSV = Path("final_data/submission_output.csv")

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def group_images(image_dir: Path) -> dict[str, list[Path]]:
    """Group image pages by their prefix (e.g. 'constituency_10_1')."""
    groups: dict[str, list[Path]] = defaultdict(list)
    for path in sorted(image_dir.glob("*.png")):
        # Strip _page# suffix to get the prefix
        prefix = re.sub(r"_page\d+$", "", path.stem)
        groups[prefix].append(path)
    # Sort pages within each group: base page first, then page2, page3, ...
    for prefix in groups:
        groups[prefix].sort(key=lambda p: (
            1 if re.search(r"_page(\d+)$", p.stem) is None else
            int(re.search(r"_page(\d+)$", p.stem).group(1))
        ))
    return dict(groups)


def ocr_group(pages: list[Path]) -> VoteExtraction:
    """Send all pages of a document to Gemini and return structured vote data."""
    parts: list[types.Part] = []
    for page in pages:
        image_bytes = page.read_bytes()
        parts.append(types.Part.from_bytes(data=image_bytes, mime_type="image/png"))
    parts.append(types.Part.from_text(text=PROMPT))

    response = client.models.generate_content(
        model="gemini-2.5-pro-preview-03-25",
        contents=parts,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": VoteExtraction.model_json_schema(),
        },
    )
    return VoteExtraction.model_validate_json(response.text)


def build_result_map(prefix: str, extraction: VoteExtraction) -> dict[str, int]:
    """Map CSV ids to extracted vote counts."""
    result: dict[str, int] = {}
    if not extraction.has_table:
        return result
    for candidate in extraction.candidates:
        csv_id = f"{prefix}_{candidate.candidate_number}"
        result[csv_id] = candidate.votes
    return result


def update_csv(template_path: Path, result_map: dict[str, int], output_path: Path) -> None:
    """Read template CSV, fill in votes, write output."""
    rows = []
    with open(template_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["id"] in result_map:
                row["votes"] = result_map[row["id"]]
            rows.append(row)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "votes"])
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    groups = group_images(IMAGE_DIR)
    print(f"Found {len(groups)} image groups")

    all_results: dict[str, int] = {}

    for i, (prefix, pages) in enumerate(groups.items(), 1):
        print(f"[{i}/{len(groups)}] {prefix} ({len(pages)} page(s))", end=" ... ", flush=True)
        try:
            extraction = ocr_group(pages)
            result_map = build_result_map(prefix, extraction)
            all_results.update(result_map)
            status = f"{len(result_map)} candidates" if extraction.has_table else "no table"
            print(status)
        except Exception as e:
            print(f"ERROR: {e}")

    update_csv(TEMPLATE_CSV, all_results, OUTPUT_CSV)
    print(f"\nDone. Output written to {OUTPUT_CSV}")
    print(f"Total rows updated: {len(all_results)}")


if __name__ == "__main__":
    main()
