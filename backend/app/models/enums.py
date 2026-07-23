import enum

class ICPSource(str, enum.Enum):
    """Tracks the origin of each ICP history record."""
    GEMINI = "GEMINI"
    USER_EDIT = "USER_EDIT"


class LeadPriority(str, enum.Enum):
    """Sales priority tier assigned by the qualification engine."""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
