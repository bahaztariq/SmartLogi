from typing import Protocol


class HistoriqueWriterPort(Protocol):
    def append(
        self,
        *,
        colis_id: int,
        statut: str,
        commentaire: str | None = None,
    ) -> None:
        """Append a delivery history entry for a parcel status event."""
