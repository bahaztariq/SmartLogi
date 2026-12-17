from typing import Protocol
from uuid import UUID


class HistoriqueWriterPort(Protocol):
    def append(
        self,
        *,
        colis_id: UUID,
        statut: str,
        commentaire: str | None = None,
    ) -> None:
        """Append a delivery history entry for a parcel status event."""
