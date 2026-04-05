# Thai Election Vote OCR Extractor

Extracts vote counts from Thai election official tally sheets (ใบสรุปผลการนับคะแนน) using **Gemini 2.5 Pro** with **structured JSON output** via Pydantic schemas.

Each scanned document image is sent to Gemini, which returns a validated, typed response — no regex parsing of free-form text.

---

## How It Works

```
PNG images  →  Gemini 2.5 Pro (multimodal + structured output)  →  VoteExtraction (Pydantic)  →  CSV
```

1. **Group images** — multi-page documents (e.g. `constituency_10_11.png`, `constituency_10_11_page2.png`, `constituency_10_11_page3.png`) are grouped by their shared prefix.
2. **Send to Gemini** — all pages of a document are sent together as image parts, followed by a Thai-election-specific prompt.
3. **Structured output** — Gemini returns JSON conforming to the `VoteExtraction` schema. Pydantic validates and parses it.
4. **Fill CSV** — extracted vote counts are written into the submission CSV using the row ID format `{prefix}_{candidate_number}`.

---

## Project Structure

```
.
├── main.py          # Entry point: orchestrates grouping, OCR, and CSV writing
├── schema.py        # Pydantic models for structured Gemini output
├── prompt.py        # System prompt for Gemini
├── final_data/
│   ├── images/      # Input: PNG scans of tally sheets
│   ├── submission_template_v4.csv   # Input: CSV template with all row IDs
│   └── submission_output.csv        # Output: filled CSV with vote counts
└── .env             # GEMINI_API_KEY goes here
```

---

## Setup

### 1. Install dependencies

```bash
pip install uv       # if not already installed
uv sync
```

Or with plain pip:

```bash
pip install google-genai python-dotenv pydantic
```

### 2. Set your Gemini API key

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your_key_here
```

### 3. Add your images

Place PNG scans inside `final_data/images/`. Name them using this convention:

| File name | Meaning |
|---|---|
| `constituency_10_1.png` | Constituency 10, document 1, page 1 |
| `constituency_10_1_page2.png` | Same document, page 2 |
| `constituency_10_1_page3.png` | Same document, page 3 |

### 4. Add the submission template

`final_data/submission_template_v4.csv` should have two columns — `id` and `votes` — with all expected row IDs pre-filled with `0`:

```csv
id,votes
constituency_10_1_1,0
constituency_10_1_2,0
...
```

---

## Run

```bash
python main.py
```

### Example console output

```
Found 47 image groups
[1/47] constituency_10_1 (1 page(s)) ... 14 candidates
[2/47] constituency_10_10 (2 page(s)) ... 16 candidates
[3/47] constituency_10_11 (3 page(s)) ... 18 candidates
[4/47] constituency_10_12 (3 page(s)) ... no table
[5/47] constituency_10_13 (1 page(s)) ... 12 candidates
...

Done. Output written to final_data/submission_output.csv
Total rows updated: 623
```

---

## Structured Output Schema

Gemini is constrained to return JSON matching this Pydantic schema (`schema.py`):

```python
class CandidateVote(BaseModel):
    candidate_number: int   # number printed next to the candidate
    votes: int              # vote count (0 if blank or crossed out)

class VoteExtraction(BaseModel):
    has_table: bool                  # False for cover pages / non-table pages
    candidates: List[CandidateVote]  # empty if has_table is False
```

### Example Gemini response (parsed)

```json
{
  "has_table": true,
  "candidates": [
    { "candidate_number": 1, "votes": 142 },
    { "candidate_number": 2, "votes": 87  },
    { "candidate_number": 3, "votes": 0   },
    { "candidate_number": 4, "votes": 315 }
  ]
}
```

This maps to output CSV rows:

```csv
id,votes
constituency_10_1_1,142
constituency_10_1_2,87
constituency_10_1_3,0
constituency_10_1_4,315
```

---

## Why Structured Output?

Standard LLM responses are free-form text that requires fragile parsing. By passing `response_mime_type: application/json` and `response_json_schema` to Gemini, the model is constrained to produce valid JSON that Pydantic can directly validate — no regex, no guessing, no hallucinated field names.

```python
response = client.models.generate_content(
    model="gemini-2.5-pro-preview-03-25",
    contents=parts,
    config={
        "response_mime_type": "application/json",
        "response_json_schema": VoteExtraction.model_json_schema(),
    },
)
result = VoteExtraction.model_validate_json(response.text)
```
