from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from decimal import Decimal
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Opportunity, OpportunityStage, UserRole
from app.schemas.opportunity import FunnelStats

router = APIRouter(prefix="/api/funnel", tags=["漏斗统计"])


@router.get("/", response_model=List[FunnelStats])
def get_funnel_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    stages = [
        OpportunityStage.LEAD,
        OpportunityStage.QUALIFIED,
        OpportunityStage.PROPOSAL,
        OpportunityStage.NEGOTIATION,
        OpportunityStage.WON,
        OpportunityStage.LOST,
    ]
    
    result = []
    
    for stage in stages:
        query = db.query(
            func.count(Opportunity.id).label("count"),
            func.coalesce(func.sum(Opportunity.estimated_amount), 0).label("total_amount")
        ).filter(Opportunity.stage == stage)
        
        if current_user.role != UserRole.MANAGER:
            query = query.filter(Opportunity.owner_id == current_user.id)
        
        stats = query.first()
        
        result.append(FunnelStats(
            stage=stage.value,
            count=stats.count or 0,
            total_amount=Decimal(stats.total_amount or 0)
        ))
    
    return result
