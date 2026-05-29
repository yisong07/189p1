from sqlalchemy import Column, Integer, DateTime, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import ENUM
from app.database import Base
from app.models.opportunity import OpportunityStage


class StageHistory(Base):
    __tablename__ = "stage_history"

    id = Column(Integer, primary_key=True, index=True)
    opportunity_id = Column(Integer, ForeignKey("opportunities.id"), nullable=False)
    from_stage = Column(ENUM(OpportunityStage, name="opportunitystage", create_type=False), nullable=True)
    to_stage = Column(ENUM(OpportunityStage, name="opportunitystage", create_type=False), nullable=False)
    changed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(Text, nullable=True)
    changed_at = Column(DateTime(timezone=True), server_default=func.now())