from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.database import get_db
from app.auth import get_current_user
from app.models import (
    User, Opportunity, OpportunityStage, StageHistory, 
    ActionPlan, MeetingNote, Account, UserRole
)
from app.schemas.opportunity import (
    OpportunityCreate, OpportunityResponse, OpportunityUpdateAmount,
    ActionPlanCreate, ActionPlanResponse, MeetingNoteCreate, 
    MeetingNoteResponse, CloseOpportunityRequest, FunnelStats,
    StageHistoryResponse
)
from app.services.stage_machine import (
    validate_stage_transition, validate_opportunity_owner, 
    TERMINAL_STAGES
)
from app.services.mock_providers import calendar_provider

router = APIRouter(prefix="/api/opportunities", tags=["机会"])


@router.post("/", response_model=OpportunityResponse, status_code=status.HTTP_201_CREATED)
def create_opportunity(
    opportunity_data: OpportunityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    account = db.query(Account).filter(Account.id == opportunity_data.account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="关联的客户不存在"
        )
    
    if current_user.role != UserRole.MANAGER and account.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只能为自己的客户创建机会"
        )
    
    new_opportunity = Opportunity(
        **opportunity_data.model_dump(),
        owner_id=current_user.id,
        stage=OpportunityStage.LEAD
    )
    db.add(new_opportunity)
    db.flush()
    
    stage_history = StageHistory(
        opportunity_id=new_opportunity.id,
        from_stage=None,
        to_stage=OpportunityStage.LEAD,
        changed_by=current_user.id,
        reason="机会创建"
    )
    db.add(stage_history)
    
    db.commit()
    db.refresh(new_opportunity)
    return new_opportunity


@router.get("/", response_model=List[OpportunityResponse])
def list_opportunities(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role == UserRole.MANAGER:
        opportunities = db.query(Opportunity).all()
    else:
        opportunities = db.query(Opportunity).filter(Opportunity.owner_id == current_user.id).all()
    return opportunities


@router.get("/{opportunity_id}", response_model=OpportunityResponse)
def get_opportunity(
    opportunity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    validate_opportunity_owner(opportunity, current_user.id, current_user.role == UserRole.MANAGER)
    
    return opportunity


@router.patch("/{opportunity_id}/amount", response_model=OpportunityResponse)
def update_opportunity_amount(
    opportunity_id: int,
    amount_data: OpportunityUpdateAmount,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    validate_opportunity_owner(opportunity, current_user.id, current_user.role == UserRole.MANAGER)
    
    if opportunity.stage in TERMINAL_STAGES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已关闭的机会无法修改金额"
        )
    
    opportunity.estimated_amount = amount_data.estimated_amount
    db.commit()
    db.refresh(opportunity)
    return opportunity


@router.post("/{opportunity_id}/advance", response_model=OpportunityResponse)
def advance_stage(
    opportunity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    if opportunity.stage in TERMINAL_STAGES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已关闭的机会无法继续推进"
        )
    
    stage_order = [
        OpportunityStage.LEAD,
        OpportunityStage.QUALIFIED,
        OpportunityStage.PROPOSAL,
        OpportunityStage.NEGOTIATION,
    ]
    
    current_index = stage_order.index(opportunity.stage)
    if current_index + 1 >= len(stage_order):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前阶段无法继续推进，请关闭机会"
        )
    
    next_stage = stage_order[current_index + 1]
    
    validate_stage_transition(opportunity, next_stage, current_user.id)
    
    old_stage = opportunity.stage
    opportunity.stage = next_stage
    db.flush()
    
    stage_history = StageHistory(
        opportunity_id=opportunity.id,
        from_stage=old_stage,
        to_stage=next_stage,
        changed_by=current_user.id,
        reason="阶段推进"
    )
    db.add(stage_history)
    
    db.commit()
    db.refresh(opportunity)
    return opportunity


@router.post("/{opportunity_id}/close", response_model=OpportunityResponse)
def close_opportunity(
    opportunity_id: int,
    close_data: CloseOpportunityRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    if opportunity.stage in TERMINAL_STAGES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="机会已关闭"
        )
    
    if close_data.stage not in [OpportunityStage.WON, OpportunityStage.LOST]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="关闭阶段只能是 won 或 lost"
        )
    
    validate_opportunity_owner(opportunity, current_user.id, current_user.role == UserRole.MANAGER)
    
    old_stage = opportunity.stage
    opportunity.stage = close_data.stage
    opportunity.close_reason = close_data.close_reason
    opportunity.closed_at = datetime.utcnow()
    db.flush()
    
    stage_history = StageHistory(
        opportunity_id=opportunity.id,
        from_stage=old_stage,
        to_stage=close_data.stage,
        changed_by=current_user.id,
        reason=close_data.close_reason or "关闭机会"
    )
    db.add(stage_history)
    
    db.commit()
    db.refresh(opportunity)
    return opportunity


@router.get("/{opportunity_id}/history", response_model=List[StageHistoryResponse])
def get_stage_history(
    opportunity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    validate_opportunity_owner(opportunity, current_user.id, current_user.role == UserRole.MANAGER)
    
    history = db.query(StageHistory).filter(
        StageHistory.opportunity_id == opportunity_id
    ).order_by(StageHistory.changed_at).all()
    return history


@router.post("/{opportunity_id}/action-plans", response_model=ActionPlanResponse, status_code=status.HTTP_201_CREATED)
def create_action_plan(
    opportunity_id: int,
    action_plan_data: ActionPlanCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    validate_opportunity_owner(opportunity, current_user.id, current_user.role == UserRole.MANAGER)
    
    calendar_event_id = calendar_provider.create_event(
        title=action_plan_data.title,
        description=action_plan_data.description,
        due_date=action_plan_data.due_date,
        owner_email=current_user.email
    )
    
    new_action_plan = ActionPlan(
        **action_plan_data.model_dump(),
        opportunity_id=opportunity_id,
        owner_id=current_user.id,
        calendar_event_id=calendar_event_id
    )
    db.add(new_action_plan)
    db.commit()
    db.refresh(new_action_plan)
    return new_action_plan


@router.get("/{opportunity_id}/action-plans", response_model=List[ActionPlanResponse])
def list_action_plans(
    opportunity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    validate_opportunity_owner(opportunity, current_user.id, current_user.role == UserRole.MANAGER)
    
    action_plans = db.query(ActionPlan).filter(
        ActionPlan.opportunity_id == opportunity_id
    ).all()
    return action_plans


@router.post("/{opportunity_id}/meeting-notes", response_model=MeetingNoteResponse, status_code=status.HTTP_201_CREATED)
def create_meeting_note(
    opportunity_id: int,
    meeting_note_data: MeetingNoteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    validate_opportunity_owner(opportunity, current_user.id, current_user.role == UserRole.MANAGER)
    
    new_meeting_note = MeetingNote(
        **meeting_note_data.model_dump(),
        opportunity_id=opportunity_id,
        created_by=current_user.id
    )
    db.add(new_meeting_note)
    db.commit()
    db.refresh(new_meeting_note)
    return new_meeting_note


@router.get("/{opportunity_id}/meeting-notes", response_model=List[MeetingNoteResponse])
def list_meeting_notes(
    opportunity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="机会不存在"
        )
    
    validate_opportunity_owner(opportunity, current_user.id, current_user.role == UserRole.MANAGER)
    
    meeting_notes = db.query(MeetingNote).filter(
        MeetingNote.opportunity_id == opportunity_id
    ).all()
    return meeting_notes
