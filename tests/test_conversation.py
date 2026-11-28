import pytest

from assistant import client, conversation
# Entre parenthèses, un import peut s’écrire sur plusieurs lignes.
from assistant.service_simule import (
    ServiceSimule,
    appel_outil,
    cle_refusee,
    delai_depasse,
    panne,
    texte,
)


# lambda nom: False : petite fonction sans nom, qui refuse toujours l’écrasement.
def poser(question, service, limites, messages=None, confirmer=lambda nom: False):
    # a if condition else b : la liste fournie, sinon une nouvelle conversation.
    messages = messages if messages is not None else conversation.nouvelle_conversation(limites)
    return conversation.poser(question, messages, service, "simule", limites, confirmer, signaler=lambda texte: None)


def test_garde_l_historique(limites):
    service = ServiceSimule([texte("Bonjour."), texte("Toujours là.")])
    messages = conversation.nouvelle_conversation(limites)
    poser("Bonjour", service, limites, messages)
    poser("Tu te souviens ?", service, limites, messages)
    contenus = [m["content"] for m in service.requetes[1]["messages"]]
    assert "Bonjour" in contenus and "Bonjour." in contenus


@pytest.mark.parametrize("erreur", [panne(), delai_depasse(), cle_refusee()])
def test_une_panne_du_service_produit_un_message(limites, erreur):
    with pytest.raises(client.ServiceIndisponible):
        poser("Bonjour", ServiceSimule([erreur]), limites)


def test_la_question_s_arrete_apres_le_nombre_maximal_d_appels(limites):
    limites["appels_outil_max"] = 3
    service = ServiceSimule([appel_outil("lire_fiche", nom="modifier-taux-tva.md")] * 4)
    messages = conversation.nouvelle_conversation(limites)
    with pytest.raises(conversation.LimiteAtteinte):
        poser("Boucle", service, limites, messages)
    assert len(service.requetes) == 4
    assert messages[-1]["role"] == "tool"
