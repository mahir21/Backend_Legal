# parser_service.py
# Parses raw text from court documents into structured hearing entries.

import re
from src.models.schemas import CourtHearing


class ParserService:
    def extract_hearings(self, text: str) -> list[CourtHearing]:
        pattern = re.compile(
            r"Event:\s*(.+?)\s+Date:\s*(\d{2}/\d{2}/\d{4})\s+Time:\s*(\d{1,2}:\d{2}\s*[APap][Mm])\s*\n"
            r"Location:\s*(.+)",
            re.MULTILINE,
        )

        seen = set()
        hearings = []

        for match in pattern.finditer(text):
            event    = match.group(1).strip()
            date     = match.group(2).strip()
            time     = match.group(3).strip()
            location = match.group(4).strip()

            key = (event.lower(), date, time)
            if key in seen:
                continue
            seen.add(key)

            hearings.append(CourtHearing(
                event=event,
                date=date,
                time=time,
                location=location,
            ))

        return hearings


parser_service = ParserService()
