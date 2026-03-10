from enum import Enum, auto
from dataclasses import dataclass


class FileType(Enum):
    VIDEO = auto()
    IMAGE = auto()
    AUDIO = auto()
    UNKNOWN = auto()


@dataclass
class FileInfo:
    file_type: FileType
    extension: str
    content_type: str
