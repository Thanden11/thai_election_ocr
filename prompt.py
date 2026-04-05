PROMPT = """
You are analyzing a Thai election official vote-tallying document (ใบสรุปผลการนับคะแนน).

Your task is to extract the vote count for every candidate listed in the document.

Rules:
- If a vote score table exists, set has_table=true and list every candidate row in order.
- If no table is visible (e.g. the page is a cover sheet or instructions only), set has_table=false and return an empty candidates list.
- candidate_number must match the number printed next to the candidate in the document.
- votes must be an integer. Use 0 for blank, crossed-out, or illegible entries.
- Do not skip any row — include all candidates even if they have 0 votes.
- If multiple pages are provided, they belong to the same document; combine all candidates across pages in order.
"""
