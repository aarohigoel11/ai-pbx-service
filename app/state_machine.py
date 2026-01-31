from enum import Enum

class CallState(str, Enum):
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    PROCESSING_AI = "PROCESSING_AI"
    FAILED = "FAILED"
    ARCHIVED = "ARCHIVED"

ALLOWED_TRANSITIONS = {
    CallState.IN_PROGRESS: {CallState.COMPLETED, CallState.FAILED},
    CallState.COMPLETED: {CallState.PROCESSING_AI},
    CallState.PROCESSING_AI: {CallState.ARCHIVED, CallState.FAILED},
    CallState.FAILED: {CallState.ARCHIVED},
}

def transition(current: CallState, new: CallState):
    if new not in ALLOWED_TRANSITIONS.get(current, set()):
        raise ValueError(f"Invalid transition {current} -> {new}")
    return new
