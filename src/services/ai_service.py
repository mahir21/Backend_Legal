# ai_service.py
# The AI brain of AnchorLex.
# Sends PDF text to OpenAI and gets structured deadlines back.
#
# EASY TO EXTEND — this is where you add more AI features:
#   - Summarise the case
#   - Classify deadline urgency
#   - Flag conflicts between deadlines
#   - Use LangChain for more complex pipelines
#   - Swap to Azure OpenAI by changing client initialisation only

import json
from openai import OpenAI, AzureOpenAI
from fastapi import HTTPException
from src.config import settings
from src.models.schemas import Deadline

# ── Client setup ──────────────────────────────────────────────────────
# Uses Azure OpenAI if Azure key is set, otherwise standard OpenAI
if settings.azure_openai_key and settings.azure_openai_endpoint:
    client = AzureOpenAI(
        api_key=settings.azure_openai_key,
        azure_endpoint=settings.azure_openai_endpoint,
        api_version="2024-02-01",
    )
    MODEL = settings.azure_openai_deployment
else:
    client = OpenAI(api_key=settings.openai_api_key)
    MODEL = settings.openai_model

# ── Prompt ────────────────────────────────────────────────────────────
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
        """
        Main extraction function.
        Sends PDF text to the AI, returns a list of Deadline objects.
        """
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Extract all deadlines from this court order:\n\n{pdf_text}",
                    },
                ],
                response_format={"type": "json_object"},
                temperature=0,  # 0 = deterministic, important for legal accuracy
            )

            content = response.choices[0].message.content
            parsed = json.loads(content)
            raw_deadlines = parsed.get("deadlines", [])

            # Convert raw dicts to Deadline Pydantic models (validates the data)
            deadlines = [
                Deadline(
                    description=d.get("description", ""),
                    date=d.get("date", "TBD"),
                    case_reference=d.get("case_reference", ""),
                )
                for d in raw_deadlines
            ]

            return deadlines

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

    # ── Future AI features go here ────────────────────────────────────

    @staticmethod
    def summarise_case(pdf_text: str) -> str:
        """
        TODO: Returns a plain-English summary of the court order.
        Useful for giving lawyers a quick overview before they review deadlines.
        """
        # response = client.chat.completions.create(
        #     model=MODEL,
        #     messages=[
        #         {"role": "system", "content": "Summarise this court order in 3 sentences."},
        #         {"role": "user", "content": pdf_text},
        #     ],
        # )
        # return response.choices[0].message.content
        return "Summary feature coming soon."

    @staticmethod
    def classify_urgency(deadline_description: str) -> str:
        """
        TODO: Returns 'high', 'medium', or 'low' urgency for a deadline.
        """
        return "medium"


ai_service = AIService()
