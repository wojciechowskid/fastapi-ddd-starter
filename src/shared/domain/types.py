from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass(frozen=True)
class EntityId:
    """Base value object for entity identifiers."""

    value: UUID = field(default_factory=uuid4)

    def __str__(self) -> str:
        return str(self.value)
