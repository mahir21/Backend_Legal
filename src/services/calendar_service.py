# calendar_service.py
# Pushes confirmed deadlines to Google Calendar or Microsoft Outlook.
# Both use OAuth2 — user must connect their calendar account first.
# TODO: Wire up real OAuth tokens stored per user in the database.

from src.models.schemas import Deadline, User


class CalendarService:
    @staticmethod
    async def sync_deadlines(
        deadlines: list[Deadline],
        provider: str,
        user: User,
    ) -> int:
        """
        Pushes deadlines to the user's calendar.
        Returns the number of events created.
        """
        if provider == "google":
            return await CalendarService._sync_google(deadlines, user)
        elif provider == "microsoft":
            return await CalendarService._sync_microsoft(deadlines, user)
        else:
            raise ValueError(f"Unknown provider: {provider}")

    @staticmethod
    async def _sync_google(deadlines: list[Deadline], user: User) -> int:
        """
        TODO: Sync to Google Calendar using the Google Calendar API.

        Steps to implement:
        1. npm install google-auth-library  (or pip install google-auth)
        2. Get user's stored OAuth token from DB
        3. For each deadline, call the Calendar API

        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build

        creds = Credentials(token=user_token_from_db)
        service = build("calendar", "v3", credentials=creds)

        for deadline in deadlines:
            event = {
                "summary": deadline.description,
                "start": {"date": deadline.date},
                "end":   {"date": deadline.date},
            }
            service.events().insert(calendarId="primary", body=event).execute()
        """
        print(f"[TODO] Sync {len(deadlines)} deadlines to Google for {user.email}")
        return len(deadlines)

    @staticmethod
    async def _sync_microsoft(deadlines: list[Deadline], user: User) -> int:
        """
        TODO: Sync to Outlook using Microsoft Graph API.

        pip install msal

        import msal, requests

        app = msal.ConfidentialClientApplication(client_id, client_secret)
        token = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])

        for deadline in deadlines:
            event = {
                "subject": deadline.description,
                "start": {"dateTime": f"{deadline.date}T09:00:00", "timeZone": "UTC"},
                "end":   {"dateTime": f"{deadline.date}T10:00:00", "timeZone": "UTC"},
            }
            requests.post(
                "https://graph.microsoft.com/v1.0/me/events",
                headers={"Authorization": f"Bearer {token['access_token']}"},
                json=event,
            )
        """
        print(f"[TODO] Sync {len(deadlines)} deadlines to Outlook for {user.email}")
        return len(deadlines)


calendar_service = CalendarService()
