from enum import Enum

class DetailIntent(Enum):
    """Enum representing the detail intent of a task"""
    DETAILED = "detailed"
    CONCISE = "concise"

    @property
    def description(self):
        """Returns the description for the detail intent"""
        if self == DetailIntent.DETAILED:
            return "Detailed response"
        elif self == DetailIntent.CONCISE:
            return "Concise response"
        else:
            raise ValueError(f"Invalid detail intent: {self}")
