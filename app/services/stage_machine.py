from typing import Optional
from app.models.opportunity import OpportunityStage, Opportunity
from fastapi import HTTPException, status


STAGE_ORDER = [
    OpportunityStage.LEAD,
    OpportunityStage.QUALIFIED,
    OpportunityStage.PROPOSAL,
    OpportunityStage.NEGOTIATION,
    OpportunityStage.WON,
    OpportunityStage.LOST,
]

TERMINAL_STAGES = {OpportunityStage.WON, OpportunityStage.LOST}


def get_next_stage(current_stage: OpportunityStage) -> Optional[OpportunityStage]:
    if current_stage in TERMINAL_STAGES:
        return None
    
    current_index = STAGE_ORDER.index(current_stage)
    if current_index + 1 < len(STAGE_ORDER) - 2:
        return STAGE_ORDER[current_index + 1]
    return None


def can_transition(
    from_stage: Optional[OpportunityStage],
    to_stage: OpportunityStage,
    opportunity: Opportunity
) -> tuple[bool, str]:
    if from_stage is None:
        if to_stage == OpportunityStage.LEAD:
            return True, ""
        return False, "初始阶段必须是 lead"
    
    if from_stage in TERMINAL_STAGES:
        return False, f"无法在 {from_stage.value} 后继续推进"
    
    if to_stage in TERMINAL_STAGES:
        return True, ""
    
    from_index = STAGE_ORDER.index(from_stage)
    to_index = STAGE_ORDER.index(to_stage)
    
    if to_index <= from_index:
        return False, "阶段只能向前推进或关闭"
    
    if to_index > from_index + 1:
        return False, "无法跳过阶段"
    
    if to_stage == OpportunityStage.PROPOSAL:
        if opportunity.estimated_amount is None or opportunity.estimated_amount <= 0:
            return False, "进入 proposal 阶段前必须填写预计金额"
    
    return True, ""


def validate_stage_transition(
    opportunity: Opportunity,
    to_stage: OpportunityStage,
    current_user_id: int
) -> None:
    if opportunity.owner_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只能操作自己创建的机会"
        )
    
    can_transition_result, error_message = can_transition(
        opportunity.stage, to_stage, opportunity
    )
    
    if not can_transition_result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )


def validate_opportunity_owner(opportunity: Opportunity, user_id: int, is_manager: bool) -> None:
    if is_manager:
        return
    
    if opportunity.owner_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只能操作自己创建的机会"
        )
