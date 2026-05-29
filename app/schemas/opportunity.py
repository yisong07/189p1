from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import datetime, date
from app.models.opportunity import OpportunityStage


class OpportunityBase(BaseModel):
    name: str
    description: Optional[str] = None


class OpportunityCreate(OpportunityBase):
    account_id: int


class OpportunityUpdateAmount(BaseModel):
    estimated_amount: Decimal


class OpportunityUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class CloseOpportunityRequest(BaseModel):
    stage: OpportunityStage
    close_reason: Optional[str] = None


class OpportunityResponse(OpportunityBase):
    id: int
    account_id: int
    owner_id: int
    stage: OpportunityStage
    estimated_amount: Optional[Decimal] = None
    close_reason: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class StageHistoryResponse(BaseModel):
    id: int
    opportunity_id: int
    from_stage: Optional[OpportunityStage] = None
    to_stage: OpportunityStage
    changed_by: int
    reason: Optional[str] = None
    changed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ActionPlanBase(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None


class ActionPlanCreate(ActionPlanBase):
    pass


class ActionPlanResponse(ActionPlanBase):
    id: int
    opportunity_id: int
    owner_id: int
    status: str
    calendar_event_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MeetingNoteBase(BaseModel):
    title: str
    meeting_date: date
    attendees: Optional[str] = None
    summary: str
    action_items: Optional[str] = None
    next_steps: Optional[str] = None


class MeetingNoteCreate(MeetingNoteBase):
    pass


class MeetingNoteResponse(MeetingNoteBase):
    id: int
    opportunity_id: int
    created_by: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FunnelStats(BaseModel):
    stage: str
    count: int
    total_amount: Decimal
