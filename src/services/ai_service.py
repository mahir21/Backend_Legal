# ai_service.py
# Sends extracted PDF text to Azure OpenAI and returns structured deadlines.

import json
from openai import AzureOpenAI
from fastapi import HTTPException
from src.config import settings
from src.models.schemas import Deadline

_client: AzureOpenAI | None = None


def _get_client() -> AzureOpenAI:
    global _client
    if _client is None:
        _client = AzureOpenAI(
            api_key=settings.azure_openai_key,
            azure_endpoint=settings.azure_openai_endpoint,
            api_version="2024-02-01",
        )
    return _client

SYSTEM_PROMPT = """
You are a legal deadline extraction assistant specialising in court orders.

Given the text of a court order or case management order (CMO), extract ALL
deadlines, due dates, and filing requirements mentioned.

Return ONLY valid JSON — no explanation, no markdown fences, nothing else.

Required format:
{
  "deadlines": [
    {
      "description": "Clear description of what is due or must happen",
      "date": "YYYY-MM-DD",
      "case_reference": "Case name or docket number if mentioned, else empty string"
    }
  ]
}

Rules:
- Extract every single date that has a legal obligation attached to it
- If a date is relative (e.g. "30 days after..."), calculate from context if possible
- If you cannot determine the exact date, include the deadline with date as "TBD"
- If no deadlines found, return: {"deadlines": []}
- Never include dates that are historical (things that already happened with no future obligation)
"""


class AIService:
    @staticmethod
    def extract_deadlines(pdf_text: str) -> list[Deadline]:
        try:
            response = _get_client().chat.completions.create(
                model=settings.azure_openai_deployment,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Extract all deadlines from this court order:\n\n{pdf_text}",
                    },
                ],
                response_format={"type": "json_object"},
                temperature=0,
            )

            content = response.choices[0].message.content
            parsed = json.loads(content)
            raw_deadlines = parsed.get("deadlines", [])

            return [
                Deadline(
                    description=d.get("description", ""),
                    date=d.get("date", "TBD"),
                    case_reference=d.get("case_reference", ""),
                )
                for d in raw_deadlines
            ]

        except json.JSONDecodeError:
            raise HTTPException(
                status_code=500,
                detail="AI returned invalid JSON. Please try again.",
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"AI extraction failed: {str(e)}",
            )

    @staticmethod
    def summarise_case(pdf_text: str) -> str:
        return "Summary feature coming soon."

    @staticmethod
    def classify_urgency(deadline_description: str) -> str:
        return "medium"


ai_service = AIService()
