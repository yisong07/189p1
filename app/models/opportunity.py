from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Numeric, func
from sqlalchemy.dialects.postgresql import ENUM
from app.database import Base
import enum


class OpportunityStage(str, enum.Enum):
    LEAD = "lead"
    QUALIFIED = "qualified"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    WON = "won"
    LOST = "lost"


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    stage = Column(ENUM(OpportunityStage, name="opportunitystage", create_type=False), default=OpportunityStage.LEAD, nullable=False)
    estimated_amount = Column(Numeric(15, 2), nullable=True)
    description = Column(Text, nullable=True)
    close_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    closed_at = Column(DateTime(timezone=True), nullable=True)