from pydantic import BaseModel, Field
from typing import List


class CandidateVote(BaseModel):
    candidate_number: int = Field(description="Candidate number as printed in the document")
    votes: int = Field(description="Vote count for this candidate (0 if crossed out or blank)")


class VoteExtraction(BaseModel):
    has_table: bool = Field(description="True if the document contains a vote score table")
    candidates: List[CandidateVote] = Field(
        description="Candidates in table row order. Empty list if has_table is False."
    )
