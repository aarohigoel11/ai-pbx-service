from sqlalchemy import Column, String, Integer, ForeignKey, Enum, Float, DateTime, func
from sqlalchemy.orm import relationship
from app.db import Base
from app.state_machine import CallState
import uuid

class Call(Base):
    __tablename__ = "calls"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    state = Column(Enum(CallState), default=CallState.IN_PROGRESS)
    last_sequence = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())

    packets = relationship("Packet", back_populates="call")
    ai_result = relationship("AIResult", back_populates="call", uselist=False)

class Packet(Base):
    __tablename__ = "packets"

    id = Column(Integer, primary_key=True, index=True)
    call_id = Column(String, ForeignKey("calls.id"))
    sequence = Column(Integer)
    data = Column(String)
    timestamp = Column(Float)

    call = relationship("Call", back_populates="packets")

class AIResult(Base):
    __tablename__ = "ai_results"

    id = Column(Integer, primary_key=True, index=True)
    call_id = Column(String, ForeignKey("calls.id"))
    transcript = Column(String)
    sentiment = Column(String)
    status = Column(String)

    call = relationship("Call", back_populates="ai_result")
