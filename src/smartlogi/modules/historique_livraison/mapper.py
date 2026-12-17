from smartlogi.modules.historique_livraison.models import HistoriqueLivraisonModel
from smartlogi.modules.historique_livraison.schemas import HistoriqueOut


def to_out(model: HistoriqueLivraisonModel) -> HistoriqueOut:
    return HistoriqueOut.model_validate(model)
