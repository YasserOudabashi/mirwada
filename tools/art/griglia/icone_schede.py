"""La scheda di ogni oggetto (US-8C32): "<forma> <tinta> [tinta2] [vN] [segno[:colore]]". La forma dice la famiglia (una fiala resta
una fiala), la variante ne cambia la sagoma, il segno e' il disegnino che racconta il nome. Rari e leggendari brillano da soli (la rarita'
viene dai dati). `doppioni()` controlla che non ce ne siano due che si confondono."""
import numpy as np

from .icone import FORME, SEGNI, T, _s
from .icone_uniche import UNICHE
from .pixel import Tela, colore, griglia

TUTTE = {**FORME, **UNICHE}
SCHEDE = dict(r.split(": ", 1) for r in """
acido_da_saggio: fiala verde v2 goccie
acqua_dello_stige: fiala notte v4 teschio
acqua_di_fonte_benedetta: fiala ciano v3 croce
acqua_di_fonte_cieca: fiala blu v0 occhio_chiuso
acqua_di_un_pozzo_che_non_trovi_piu: pozzo ciano domanda
acqua_sorgiva: fiala ciano v4 onda
balsamo_di_silenzio: polvere argento blu v5 zitto:ink
catalizzatore_proibito: fiala viola v2 x:yellow
cerone_da_palcoscenico: polvere bianco rosso v5 faccia:red
ectoplasma: fiala ciano v0 fantasma
enzima_dormiente: fiala rosa v1 zeta:purple_d
essenza_di_biblioteca: fiala ambra v3 libretto:brown_dd
essenza_spettrale: fiala argento v2 fantasma:slate
estratto_di_muscolo: fiala rosso v3 pugno
fiala_di_luna_piena: fiala notte v0 luna_piena:cream
fiele_di_demone: fiala muschio v4 corna:yellow
inchiostro_che_copia_da_solo: fiala nero ciano v5 due
inchiostro_che_non_si_cancella: fiala rosso nero v5 infinito
inchiostro_di_due_mondi: fiala viola ambra v6
inchiostro_di_seppia_abissale: fiala nero blu v7 seppia
inchiostro_ferrogallico: fiala ruggine ferro v7 ruota
inchiostro_luminescente: fiala oro ciano v7 sole
inchiostro_simpatico_rubato: fiala vetro osso v5 occhio_chiuso:slate
inchiostro_stellare: fiala blu argento v5 stelle
luce_di_luna_imbottigliata: fiala oro v1 luna
miele_selvatico: miele ambra
nebbia_del_limbo: fiala argento v1 nebbia:slate
olio_conduttore: fiala ambra v2 fulmine
ombra_imbottigliata: fiala nero v0 occhi
ombra_ritagliata_con_le_forbici: ombra nero rosso
quintessenza_distillata: fiala viola v4 stella:yellow
ricordo_altrui_in_bottiglia: fiala rosa v0 faccia:purple_d
sangue_di_cervo: fiala rosso v0 palchi
sangue_di_gufo_lunare: fiala vino v4 gufo:cream
sangue_di_lupo: fiala rosso v1 zampa
sangue_di_toro: fiala rosso v2 toro
sangue_rappreso: fiala vino v3 crepa
sangue_di_ogni_bestia: fiala vino v2 zampa
goccia_di_linfa: goccia verde v0 foglia
goccia_di_prima_pioggia: goccia blu v4
lacrima_di_amante: goccia rosa v0 cuore:red
lacrima_di_luna: goccia argento v0 luna:blue
lacrima_di_paladino: goccia oro v0 croce:brown
lacrima_di_vedova: goccia nero v1 rosa
linfa_di_gigante: goccia muschio v2 pugno
mercurio_filosofale: goccia argento v2 mercurio
resina_conservante: goccia ambra v3 insetto:brown_dd
resina_di_ferro: goccia ferro ruggine v3 ruota:amber
rugiada_notturna: goccia ciano verde v5
ambra_grigia: cristallo argento v1 onda
cristallo_di_riferimento: cristallo ciano v0 righe:slate_d
cristallo_mnemonico: cristallo viola v0 occhio
frammento_di_alba: cristallo ambra v2 sole
frammento_di_cielo_notturno: cristallo blu v1 stelle
frammento_di_luna: luna argento
frammento_di_notte_primordiale: cristallo notte v2 luna:cream
memoria_cristallizzata: cristallo rosa v3 casa:purple_d
ossidiana_decaduta: cristallo nero v0 ala
pietra_di_marea: cristallo ferro v5
pietra_di_soglia: pietra_soglia pietra
prisma_che_devia_la_luce: cristallo bianco v4
scheggia_divina: cristallo oro v2 raggi:white
tempo_solidificato: cristallo ciano v3 clessidra:navy
acciaio_stellare: lingotto ferro v0 stella
argento_annerito: lingotto nero v1 luna
argento_benedetto: lingotto argento v0 croce
ferro_delle_lapidi: lingotto ferro v1 teschio
ferro_temperato: lingotto ruggine v0 fiamma:yellow
lega_beyonder: lingotto viola v0 occhio:white
lega_impossibile_da_replicare: lega ciano viola
metallo_impossibile: impossibile oro blu
oro_bianco: lingotto osso v2 stella6:orange_d
platino_rituale: lingotto argento v1 runa
argilla_rossa_del_fiume: polvere rosso v6 onda
cenere_di_bosco: polvere pietra v0 albero
cenere_di_re: polvere nero oro v5 corona:yellow
cenere_di_spirito: polvere argento ferro v2 fantasma
cenere_di_stella_morta: polvere notte v0 stella
creta_del_primo_uomo: omino terra
gessetto_che_disegna_porte: disegno_porte bianco
gesso_consacrato: polvere bianco v4 croce:orange_d
polline_dorato: polvere oro verde v2 fiorellino
polvere_di_arena: polvere osso terra v1 spada
polvere_di_confine: polvere terra v3 linea:yellow
polvere_di_crepuscolo: polvere viola ambra v2 sole
polvere_di_gesso_stellare: polvere bianco v3 stella:blue_d
polvere_di_incubo: polvere notte nero v1 occhi:red
polvere_di_meteora: meteora ferro
polvere_di_ossario: polvere osso pietra v2 osso
polvere_di_pagine_antiche: pagine legno
polvere_di_sale_nero: polvere nero legno v2 punti
polvere_di_specchio_incrinato: polvere ciano v0 crepa
polvere_di_terza_vista: polvere viola v3 occhio:purple_d
polvere_di_un_oggetto_gia_distrutto: distrutto pietra bronzo
polvere_di_un_piano_gia_chiuso: piano_chiuso pietra
polvere_ossa: polvere osso v0 teschio:brown
polvere_reagente: polvere verde ferro v5 triangolo:ink
sabbia_del_sonno_rubata: polvere ambra blu v1 zeta
sabbia_di_due_deserti_lontani: due_sabbie ambra vino
sabbia_di_meridiana_notturna: polvere bronzo blu v2 luna
sale_della_veglia_eterna: polvere bianco nero v5 occhio:blue_d
sale_della_vita: polvere rosa verde v5 cuore:red_d
sale_di_roccia: cristallo rosa v1
sale_scarlatto: polvere rosso argento v2 luna:red_d
sale_versato: saliera bianco ferro
terra_di_cimitero: terra_tomba terra
terriccio_di_prima_luna: polvere terra legno v1 luna
zolfo_delle_fosse: polvere oro v6 fiamma:red_d
scarto_alchemico: polvere muschio v6 x
fiore_che_sboccia_solo_di_notte: fiore notte argento v2 luna
fiore_di_camomilla_selvatica: fiore bianco oro v2
fiore_di_luna: fiore argento ciano v0 luna:cream
petalo_di_belladonna: fiore viola v4
petalo_solare: fiore ambra v4 sole
rosa_che_non_appassisce: fiore rosso v5
corona_di_papavero_nero: corona nero rosso v1
ultima_foglia_dell_autunno: erba ambra terra v4
erba_lunare: erba ciano argento v0 luna:cream
muschio_di_caverna: erba muschio v1
muschio_luminoso: erba oro v1 stelle
quadrifoglio_a_cinque_foglie: erba verde v2
spiga_dorata: erba oro v3
vischio_che_si_aggrappa: erba verde terra v5
fungo_a_specchio: fungo argento ciano v1
fungo_cavernicolo: fungo viola osso v0
muffa_sepolcrale: fungo muschio argento v2
radice_amara: radice terra verde v0 x:green
radice_che_beve: radice legno ciano v0 goccina:cyan
radice_crepuscolo: radice viola ambra v0
corteccia_febbrifuga: radice terra v1 croce
radice_di_ferro_lunare: radice ferro v3 luna
radice_di_immortelle: radice osso ambra v0 infinito
radice_di_mandragora_urlante: radice legno verde v2 bocca:red
radice_di_quercia: radice terra legno v5
radice_di_valeriana: radice osso rosa v0
radice_di_veggente: radice legno viola v0 occhio
radice_maestra: radice bronzo oro v5 corona:yellow
verme_che_mangia_i_minuti: minuti rosa rosso
ghianda_millenaria: seme bronzo terra v0
seme_del_primo_giorno: seme oro v1 sole
seme_dell_albero_madre: seme terra v1 albero
seme_di_stella_cadente: seme oro ambra v5
seme_dormiente: seme legno v1 zeta
tredicesimo_grano_di_rosario: seme terra oro v3
trottola_di_legno_intagliata: seme legno rosso v4
ala_di_falena_crepuscolare: piuma bronzo viola v1
colomba_che_non_esiste: piuma ciano v2
piuma_di_civetta_nera: piuma nero ferro v0
ossa_di_gatto_nero: osso osso v1
osso_di_pugile: osso osso rosso v3
articolazione_di_marionetta: osso legno rosso v2
dente_di_teschio: zanna osso v0 crepa:brown_d
spina_dell_ultimo_inverno: zanna ciano argento v2 fiocco:cyan
spina_di_rovo_antico: zanna terra muschio v2 rosa:red
zanna_di_latte: zanna bianco oro v1
corno_di_alce_spettrale: corno ciano v0 fantasma
corno_da_richiamo_intagliato: corno osso rosso v1
occhio_che_non_dorme: occhio blu v0
occhio_del_gufo_del_giudizio: occhio oro terra v1
occhio_di_vetro_nero: occhio nero oro v2
cellula_madre: cuore verde rosso v5
cuore_che_non_si_ferma: cuore rosso vino v1 battito
cuore_condiviso: cuore rosso blu v6
cuore_del_pianeta: pianeta verde
cuore_di_montagna: montagna pietra rosso
cuore_di_quercia_madre: quercia verde
fegato_sempre_rigenerato: cuore vino v2 spirale:pink
lingua_d_argento_falsa: cuore argento v3
placenta_di_pietra: placenta rosso
tendine_di_lupo: cuore rosa rosso v4
ultimo_battito: cuore vino v0 battito:pink
pelo_di_lupo_bianco: pelo bianco rosso v0 zampa
muta_di_pelle_altrui: pelo osso v1
spazzola_da_scavo: pelo osso legno v2
filo_d_argento_lunare: filo argento blu v1 luna:navy
filo_del_burattinaio: filo rosso legno v1 mano
filo_dell_oblio: filo nero v0 spirale
filo_delle_parche: filo oro terra v1 clessidra:brown_d
filo_di_lana_rossa: filo rosso v0
filo_di_lutto: filo nero argento v1 croce
filo_reciso_dalle_parche: filo oro argento v3
filo_spirituale_annodato: filo ciano v5
filo_teso_tra_due_stanze: due_stanze rosso legno
corda_di_impiccato: filo legno v2
cardine_arrugginito_di_una_porta_perduta: chiave ruggine ferro v6
cardine_del_cielo: chiave blu oro v6 stelle
chiave_che_chiude_e_non_apre: chiave ferro v2 x:red
chiave_d_ossa: chiave osso v3
chiave_dell_oltretomba: chiave nero v3 bara:cyan
chiave_di_cifrario: chiave bronzo v0 lettere:cyan
chiave_di_ogni_serratura: chiave oro v4 infinito:white
chiave_di_soluzione: chiave verde v1 domanda:cream
chiave_fatta_di_luce_di_stella: chiave ciano v4 stella6
chiave_senza_denti: chiave argento v8
grimaldello_cantante: chiave argento rosso v5 nota
serratura_dell_orizzonte: chiave blu oro v7 linea
ago_che_cuce_il_fato: chiodo argento viola v2 occhio:yellow
chiodo_arrugginito_di_forca: chiodo ruggine osso v6
chiodo_di_bara: chiodo nero terra v7
chiodo_di_ferro_freddo: chiodo ciano v1 fiocco:cyan
chiodo_nell_ingranaggio_del_fato: chiodo ferro oro v5
punta_d_argento: chiodo argento v3
stilo_di_ossidiana: chiodo nero argento v4
asso_sempre_in_cima_al_mazzo: carta bianco rosso v1 asso:ink
battuta_finale_mai_detta: fumetto bianco rosso
biglietto_della_lotteria_vincente: carta oro ambra v2 cento
biglietto_di_sola_andata_e_ritorno: carta osso blu v2 andata:blue_d
carta_carbone_dell_anima: carta nero blu v0 fantasma:cyan
carta_millimetrata: carta bianco v7 battito
carta_stellare_con_una_stella_in_piu: pergamena blu v4
cavillo_primordiale: carta osso rosso v10
contratto_con_la_clausola_nascosta: carta osso rosso v6 occhio_chiuso:red_d
copione_del_mondo_con_le_correzioni: copione carta
costante_universale_incrinata: costante pietra
domanda_senza_risposta: domanda oro blu
lettera_mai_consegnata: carta carta rosso v3 cuore:yellow
numero_che_non_dovrebbe_esistere: carta nero v8 numero:yellow
pagina_strappata_da_un_diario: carta carta v4 goccia
regola_locale_scritta_a_matita: regolamento bianco v1
riga_bianca_nel_regolamento_del_mondo: regolamento bianco viola v0
ritratto_che_cambia_faccia: ritratto blu oro v0
ritratto_di_te_da_bambino: ritratto ciano legno v1
sillaba_di_un_nome_non_tuo: testo_vivo carta viola
taccuino_di_appunti: libro ruggine ferro v1 righe:cream
primo_libro_mai_scritto: libro oro v3 raggi:amber
grimorio_bianco: libro bianco argento v2 stella:purple
quaderno_di_appunti_sulle_maree: libro blu rosso v1 onda
mappa_che_si_ripiega_su_se_stessa: pergamena osso rosso v2 spirale
mappa_delle_costellazioni_perdute: pergamena argento blu v1 costellazione:blue_d
pergamena_a_doppia_faccia: pergamena bronzo ferro v1 due:brown_dd
pergamena_di_qualita: pergamena osso rosso v0 stella
pergamena_hermit: pergamena viola oro v0 occhio
pergamena_ambrosia: pergamena oro rosa v1 goccia2:red_d
progetto_del_mondo_perfetto: pergamena blu v3
lente_di_lungo_fuoco: specchio ciano oro v2
lente_graduata: specchio ciano ferro v6
lente_puntata_sempre_a_nord: specchio ciano ferro v1 freccia:red
specchio_annerito: specchio nero argento v0
specchio_annerito_dal_fumo: specchio nero bronzo v5 nebbia:grey
specchio_che_non_riflette_nessuno: specchio argento viola v5 fantasma
specchio_che_riflette_un_altro: specchio ciano viola v0 faccia:purple_d
specchio_da_borsetta_a_due_facce: specchio ciano rosa v3
specchio_da_camerino_incrinato: specchio ciano terra v4 crepa:ink
specchio_di_luna_nera: specchio notte argento v5 luna
moneta_caduta_sempre_di_taglio: moneta oro v1
moneta_del_traghettatore: moneta argento v0 nave:slate_d
obolo_di_bronzo: moneta bronzo v0 gufo
refurtiva_dimenticata: moneta oro v3 x
segreto_sigillato_in_cera_nera: sigillo nero v0 serratura:yellow
sigillo_di_ceralacca: sigillo rosso v0 corona:yellow
timbro_di_ogni_potere: sigillo rosso legno v5 stella
voto_infranto_alla_radice: sigillo verde v0 crepa:ink
sigillo_del_guardiano: sigillo viola pietra v4 porta
sigillo_argenteo: sigillo argento ferro v1 sole:blue_d
sigillo_del_declino: sigillo ruggine ferro v3 clessidra:cream
sigillo_della_mano: sigillo blu bronzo v1 mano
sigillo_dell_autorita: sigillo rosso oro v3 corona:yellow
sigillo_ombra_fame: sigillo nero viola v2 bocca:red
sigillo_difesa_minore: sigillo blu argento v4 scudetto
sigillo_vento_leggero: sigillo ciano bianco v2 vento:blue_d
sigillo_mira_ferma: sigillo rosso ferro v1 bersaglio
sigillo_custode: sigillo verde oro v4 occhio
sigillo_eco_lama: sigillo ciano ferro v3 due:navy
sigillo_sangue_avido: sigillo rosso nero v2 goccia
astrolabio_tascabile: ingranaggio oro blu v1
bilancia_di_precisione: ingranaggio bronzo oro v2
bussola_che_punta_a_dove_vuoi_tu: ingranaggio oro v3 cuore:red
ingranaggio_di_precisione: ingranaggio bronzo v0
prima_ruota_mai_costruita: ingranaggio oro blu v4
telaio_di_precisione_assoluta: ingranaggio legno blu v5 ruota:yellow
clessidra_che_cola_all_indietro: clessidra ciano oro
calice_incrinato: calice oro vino v0
crogiolo_indistruttibile: calice ferro ambra v1 fiamma
boccale_dei_contrabbandieri: calice legno ferro v2
campana_incrinata: campana bronzo ferro v0
campanaccio_di_capra_smarrita: campana ferro legno v2 fiorellino
sonaglio_che_confonde: campana rosso legno v1 spirale:purple
maschera_senza_lineamenti: maschera bianco rosso v0
naso_finto_di_ceramica: maschera rosso ferro v1
corona_di_ossa: corona osso nero v0 teschio
mitra_di_vescovo_apostata: corona viola oro v2
scettro_pallido: corona argento ciano v3
angolo_di_stanza_che_non_esiste: porta viola blu v3 domanda
distanza_ridotta_a_zero: porta blu rosso v4
frammento_di_una_porta_tra_i_mondi: porta viola legno v2 stelle
il_confine_del_mondo: porta blu v5
porta_che_non_c_e_mai_stata: porta blu ciano v1
prima_porta_mai_aperta: porta legno rosso v6 stella6
soglia_tra_tutto_e_tutto: porta notte ambra v7
codice_della_vita_inciso: tavoletta pietra verde v5
croce_di_legno_del_burattinaio: tavoletta legno v1
frammento_di_tavoletta: tavoletta bronzo v0 lettere:brown_dd
reliquia_profanata: tavoletta vino oro v3 x
stele_di_rosetta_infranta: tavoletta pietra v2 runa
dado_truccato: dado bianco
lama_di_luce_solidificata: spada oro argento
spadone_della_dogana: spada ferro legno v1
scudo_fuso: scudo rosso ferro croce
cesto_di_vimini_intrecciato: cesto legno terra
cappello_a_cilindro_senza_fondo: stoffa nero rosso v1 spirale:cyan
cilindro_a_doppio_fondo: stoffa nero viola v0 due
cuscino_di_un_dormiente_inquieto: stoffa blu argento v2 zeta
guanto_del_borseggiatore: stoffa nero ferro v3 moneta
sipario_di_velluto_polveroso: stoffa vino v4
stendardo_lacero: stoffa rosso v5 teschio
suola_consumata_da_mille_strade: stoffa legno osso v6
velo_di_mezzanotte: stoffa notte v7 stelle
cera_di_candela_rituale: candela viola v0 stella6:yellow
cera_di_veglia: candela bianco bronzo v1
incenso_dei_riti: candela rosso oro v3 sole:brown_dd
incenso_di_cenere: candela pietra ferro v2
incenso_di_mirra: candela ambra bronzo v4
mano_di_gloria: candela osso v5 x
caratteristica_del_gigante: sfera oro ambra v4 pugno
eco_di_un_istante_gia_passato: sfera ciano blu v5 clessidra:navy
eco_di_un_potere_visto_una_volta_sola: sfera viola viola v5 occhio
favilla_del_titano_incatenato: titano oro
nucleo_del_crepuscolo: crepuscolo ambra notte
nucleo_spirituale_stabile: sfera ciano oro v1 spirale:blue_d
prima_notte_del_mondo: sfera nero notte v2 luna:cream
respiro_dell_oceano: soffio blu ciano v2
respiro_della_foresta_del_mondo: soffio verde ciano v3
respiro_finale: soffio argento v1 teschio
silenzio_tra_due_battiti: silenzio rosso argento
soffio_di_spettro: soffio ciano v1 occhi:navy
ultimo_respiro: soffio argento ciano v0 piuma
ultimo_respiro_del_giorno: giorno_finito ambra notte
voce_del_gigante: voce pietra ambra v2
voce_di_creatura_mai_vista: voce verde oro v0 domanda
voce_registrata_su_cera: voce ambra v1
""".strip().split("\n"))


def _brillio(t, grande):
    """La stellina delle rare (gialla) e delle leggendarie (piu' grande, col cuore bianco), nell'angolo piu' libero."""
    g = ["...y...", "...y...", "..yyy..", "yyywyyy", "..yyy..", "...y...", "...y..."] if grande else ["..y..", "..y..", "yywyy", "..y..", "..y.."]
    n, m = len(g), {"y": colore("yellow"), "w": colore("white")}
    posti = sorted(((t.a[max(y - 1, 0):y + n + 1, max(x - 1, 0):x + n + 1].sum(), i, x, y) for i, (x, y) in enumerate(((31 - n, 1), (1, 1), (31 - n, 31 - n), (1, 31 - n)))))
    _, i, x, y = posti[0]
    griglia(t, g, m, x, y, "brillio")
    if grande:                                         # una seconda piccola nell'angolo opposto
        griglia(t, [".y.", "ywy", ".y."], m, 28 - x if x < 9 else 1, 28 - y if y < 9 else 1, "brillio2")


def _centra(oid, f):
    """Disegna su una tela piu' larga e riporta la figura dentro le 32 caselle, con 1 px libero per il contorno."""
    g = Tela(36, 36)
    f(g)
    ys, xs = np.nonzero(g.a)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    assert y1 - y0 < 30 and x1 - x0 < 30, f"{oid}: {x1 - x0 + 1}x{y1 - y0 + 1} px, ne entrano 30x30"
    dy, dx = (max(1 - a, 0) or min(30 - b, 0) for a, b in ((y0, y1), (x0, x1)))
    t = Tela(32, 32)
    t.a[y0 + dy:y1 + dy + 1, x0 + dx:x1 + dx + 1] = g.a[y0:y1 + 1, x0:x1 + 1]
    t.col[y0 + dy:y1 + dy + 1, x0 + dx:x1 + dx + 1] = g.col[y0:y1 + 1, x0:x1 + 1]
    return t


def disegna(oid, rarita="comune"):
    forma, *pezzi = SCHEDE[oid].split()
    tinte = [p for p in pezzi if p in T]
    v = next((int(p[1:]) for p in pezzi if p[0] == "v" and p[1:].isdigit()), 0)
    segno = next((p for p in pezzi if p.split(":")[0] in SEGNI and p not in T), None)
    strani = [p for p in pezzi if p not in T and p != segno and not (p[0] == "v" and p[1:].isdigit())]
    assert not strani, f"{oid}: {strani} non e' una tinta, una variante o un segno"
    t = _centra(oid, lambda g: TUTTE[forma](g, T[tinte[0]], T[tinte[1] if len(tinte) > 1 else "oro"], v, segno, rarita in ("raro", "leggendario")))
    if rarita in ("raro", "leggendario"):
        _brillio(t, rarita == "leggendario")
    t.contorno()
    return t.immagine()


def distanza(a, b):
    """Quanto due icone sono diverse, 0..1: i pixel che cambiano fra quelli pieni (il colore conta se cambia davvero)."""
    a, b = (np.asarray(x.convert("RGBA")).astype(int) for x in (a, b))
    pieni = (a[..., 3] > 0) | (b[..., 3] > 0)
    diversi = (a[..., 3] != b[..., 3]) | (np.abs(a[..., :3] - b[..., :3]).sum(-1) > 60)
    return (diversi & pieni).sum() / max(pieni.sum(), 1)


def doppioni(icone, soglia=0.12):
    """Le coppie di icone (id -> immagine) che si confondono."""
    n = list(icone)
    return [(round(d, 3), x, y) for i, x in enumerate(n) for y in n[i + 1:] if (d := distanza(icone[x], icone[y])) < soglia]
