import uuid
from datetime import date
from typing import Optional


class MockCalendarProvider:
    def create_event(
        self,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[date] = None,
        owner_email: Optional[str] = None
    ) -> str:
        event_id = f"MOCK-CAL-{uuid.uuid4().hex[:12].upper()}"
        return event_id
    
    def get_event(self, event_id: str) -> dict:
        return {
            "event_id": event_id,
            "title": "Mock Event",
            "status": "mock",
            "provider": "MockCalendarProvider"
        }
    
    def delete_event(self, event_id: str) -> bool:
        return True


class MockEmailProvider:
    def send_email(
        self,
        to: str,
        subject: str,
        body: str
    ) -> bool:
        print(f"[MockEmailProvider] 发送邮件到 {to}: {subject}")
        return True


class MockCRMSyncProvider:
    def sync_opportunity(self, opportunity_id: int) -> dict:
        return {
            "opportunity_id": opportunity_id,
            "sync_status": "success",
            "external_id": f"MOCK-CRM-{opportunity_id}"
        }


calendar_provider = MockCalendarProvider()
email_provider = MockEmailProvider()
crm_sync_provider = MockCRMSyncProvider()
