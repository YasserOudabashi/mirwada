"""Le pose dei nemici umani (nemico_base: idle 6, walk 8, anticipo 4, attack 6, stagger 4, death 10) prese da quelle
di Enel: l'arma sempre in mano, il tell (anticipo) e' la carica del colpo pesante col lampo negli occhi, l'attacco e'
il colpo che parte da li', stagger e morte sono hurt e death con l'arma in mano finche' non cadono (poi e' a terra)."""
from . import personaggio as P

IN_MANO = dict(arma=(-20, 25), braccio_r=(24, 18, 40))
ASTA = dict(arma=(84, 15), braccio_r=(26, 24, 58))      # lancia, alabarda, stendardo: dritti, il calcio verso terra


def _rifai(chiavi, da, a, extra=None, togli=("due_mani",)):
    """Le chiavi fra il tempo `da` e `a`, riportate su 0..1."""
    fuori = []
    for t, p in chiavi:
        if da - 1e-6 <= t <= a + 1e-6:
            q = {k: x for k, x in p.items() if k not in togli}
            fuori.append(((t - da) / (a - da), {**q, **(extra or {})}))
    return fuori


def _con_arma(chiavi, in_mano):
    return [(t, {**{k: x for k, x in p.items() if k != "arma_su"}, **in_mano}) for t, p in chiavi]


def anim_nemico(due_mani=False, asta=False):
    in_mano = ASTA if asta else IN_MANO
    colpo = {"presa": 18.0} if asta else {}       # le aste si colpisce tenendole a meta': la punta resta nella cella
    presa = {"arma": in_mano["arma"]}            # colpito: il braccio e' quello della posa, l'arma resta in mano
    togli = () if due_mani else ("due_mani",)
    hv = P.ANIM["attack_heavy"]["chiavi"]
    return {
        "idle": {"chiavi": _con_arma(P.ANIM["idle"]["chiavi"], in_mano)},
        "walk": {"chiavi": _con_arma(P.ANIM["walk"]["chiavi"], in_mano)},
        "anticipo": {"chiavi": _rifai(hv, 0.0, 5 / 11, {"lampo": True, **colpo}, togli)},
        "attack": {"chiavi": _rifai(hv, 5 / 11, 1.0, colpo, togli)},
        "stagger": {"chiavi": _con_arma(P.ANIM["hurt"]["chiavi"], presa)},
        "death": {"chiavi": [(t, {**p, "arma_a_terra": t > 0.3})
                             for t, p in _con_arma(P.ANIM["death"]["chiavi"], presa)]},
    }
