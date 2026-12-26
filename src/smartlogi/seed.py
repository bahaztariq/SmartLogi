"""Create the first GESTIONNAIRE account from GESTIONNAIRE_EMAIL / GESTIONNAIRE_PASSWORD.

Run: uv run python -m smartlogi.seed   (does nothing if not configured or already created)
"""

from smartlogi.core.config import get_settings
from smartlogi.infrastructure.database import SessionLocal
from smartlogi.modules.auth.models import Role
from smartlogi.modules.auth.repository import SqlAlchemyUserRepository
from smartlogi.modules.auth.security import hash_password

# load the tables users points to (livreurs, clients_expediteurs)
from smartlogi.modules.clients_expediteurs import models as _clients  # noqa: F401
from smartlogi.modules.colis import models as _colis  # noqa: F401
from smartlogi.modules.destinataires import models as _destinataires  # noqa: F401
from smartlogi.modules.historique_livraison import models as _historique  # noqa: F401
from smartlogi.modules.livreurs import models as _livreurs  # noqa: F401
from smartlogi.modules.zones import models as _zones  # noqa: F401


def main() -> None:
    settings = get_settings()
    if not settings.gestionnaire_email or not settings.gestionnaire_password:
        print("GESTIONNAIRE_EMAIL / GESTIONNAIRE_PASSWORD not set, skipping seed")
        return

    with SessionLocal() as session:
        repository = SqlAlchemyUserRepository(session)
        if repository.get_by_email(settings.gestionnaire_email) is None:
            repository.create(
                email=settings.gestionnaire_email,
                hashed_password=hash_password(settings.gestionnaire_password.get_secret_value()),
                role=Role.GESTIONNAIRE.value,
            )
            session.commit()
            print(f"Gestionnaire {settings.gestionnaire_email} created")


if __name__ == "__main__":
    main()
