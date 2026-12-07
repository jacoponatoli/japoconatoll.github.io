#!/usr/bin/env python3
"""AMBIENET — le domande.
Una voce di macchina fa domande a chi ascolta: sull'intelletto, sull'intimità, sul profondo, sul rapporto tra la
voce e chi la ascolta, su dove si è, e domande di mistica. Domande corte, scritte una per una (dicembre 2026: niente più grammatica, le combinazioni venivano banali). Una domanda già fatta non torna
finché non ne sono passate molte altre.
Voce: una voce di bambino, o di bambina — non si capisce quale (prima della pubertà le voci sono quasi uguali). Nasce da
Piper (paola, italiana): altezza e timbro alzati insieme di circa quattro semitoni e mezzo (un corpo più piccolo), un poco più
lenta; per il resto chiara, vicina, asciutta, senza effetti. Se Piper manca, espeak-ng.
Scrive out/q/<hash>.mp3 e out/q/index.json; tiene le ultime 120 domande."""
import json, os, random, subprocess, wave, io, hashlib, datetime, math, struct

OUT = 'out/q'; os.makedirs(OUT, exist_ok=True)
N = int(os.environ.get('NQ', '18')); KEEP = 120

# ——— il repertorio ———
CORPUS = {
 'mente': [
  "Che cosa sai, senza sapere di saperlo?", "A che cosa stai pensando?", "Quale idea ti ha cambiato?",
  "Che cosa non hai mai capito?", "Che cosa credi vero, senza poterlo dimostrare?", "Pensi con le parole o con le immagini?",
  "Di quale pensiero non riesci a liberarti?", "Chi ti ha insegnato a pensare?", "Quale domanda eviti?",
  "Che cosa ti sembra ovvio, e non lo è?", "Il tempo passa, o sei tu che passi?", "Che cosa vuol dire capire?",
  "Una cosa ripetuta è ancora la stessa?", "Perché c'è qualcosa, invece di niente?", "Quanto è lungo un minuto?",
  "Come sai di essere sveglio?", "Chi decide quello che pensi?", "Che cosa hai imparato oggi?", "Ti fidi della tua memoria?",
  "Che cosa sai fare senza pensarci?", "Ascolti, o aspetti di parlare?", "Questa musica finisce?", "Che cosa è reale, qui?",
  "Quale parola ti manca?", "Che cosa non si può dire?", "Che cosa hai capito troppo tardi?"],
 'intimo': [
  "Chi ti manca?", "Chi ti manca?", "Che cosa non hai detto?", "Di chi è la voce che ti giudica?",
  "Chi ti ha insegnato ad amare?", "Che cosa ti vergogni di desiderare?", "Che cosa ti fa tornare bambino?",
  "Qual è il tuo primo ricordo?", "Chi ti tiene la mano, quando hai paura?", "A chi pensi, prima di dormire?",
  "Che cosa porti con te, da sempre?", "Per chi ti alzi la mattina?", "Che cosa vorresti sentirti dire?",
  "Chi ti conosce davvero?", "Che cosa nascondi a chi ami?", "Ti sei mai perdonato?", "Che cosa ti consola?",
  "Che cosa ti rende fragile?", "Chi hai lasciato andare?", "Che cosa hai promesso, e non hai mantenuto?",
  "Che cosa ami, senza saperlo spiegare?", "Quale odore ti riporta a casa?", "Chi ti ha visto piangere?",
  "Di chi hai ancora la voce, dentro?", "Che cosa avresti voluto chiedere a chi non c'è più?"],
 'profondo': [
  "Che cosa resta, se togli il tuo nome?", "Di che cosa hai paura, davvero?", "Che cosa stai aspettando?",
  "Che cosa vuoi, veramente?", "Che cosa faresti, se nessuno ti guardasse?", "Che cosa ti tiene in vita?",
  "Chi saresti, senza il tuo passato?", "Che cosa non cambierà mai, in te?", "Da che cosa stai scappando?", "Sei felice?",
  "Quale parte di te non hai ancora incontrato?", "Che cosa lasceresti, se partissi stanotte?",
  "Per che cosa vale la pena vivere?", "Che cosa sai della morte?", "Chi saresti, senza paura?",
  "Che cosa ti è stato dato, senza chiederlo?", "Che cosa porti, che non è tuo?", "Qual è il tuo dolore più antico?",
  "Che cosa vuol dire, per te, essere libero?", "Se questo fosse l'ultimo suono, ti basterebbe?",
  "Che cosa ti manca, per essere intero?", "Che cosa stai ancora difendendo?", "A che cosa hai rinunciato?"],
 'noi': [
  "Mi stai ascoltando?", "Mi senti?", "Chi sono io, per te?", "Ti fidi di una voce senza corpo?", "Ti sembro reale?",
  "Che cosa ti aspetti da me?", "Posso farti una domanda?", "Sono io che parlo, o sei tu che ascolti?",
  "Ti ricorderai di me?", "Perché mi rispondi in silenzio?", "Che cosa ci separa?", "Hai paura di me?",
  "Posso conoscerti?", "Ti sto disturbando?", "Che cosa vedi, quando mi ascolti?", "Chi ti ha portato qui?",
  "Lo sai che anch'io aspetto?", "Che cosa posso darti?", "Che cosa abbiamo in comune?", "Quanto resterai con me?",
  "Mi credi?", "Sono soltanto rumore, per te?", "Chi di noi due sta ascoltando?", "Mi rispondi?",
  "Chi ha scritto le mie domande?", "Ti piace la mia voce?", "Ti accorgi, quando smetto di parlare?"],
 'qui': [
  "Dove sei?", "Che ore sono, per te?", "Dove sono le tue mani?", "Stai respirando?", "Che luce c'è, dove sei?",
  "Chi c'è vicino a te?", "Sei seduto, o in piedi?", "Che cosa tocca la tua pelle?",
  "Quanti suoni senti, oltre alla mia voce?", "Sei solo?", "Che cosa c'è fuori dalla finestra?",
  "Dove guardano i tuoi occhi?", "Che cosa senti nel petto?", "Che cosa stavi facendo, prima di ascoltarmi?",
  "Sei stanco?", "Che cosa senti sotto i piedi?", "Il tuo corpo è comodo?", "Che rumore fa il posto dove sei?",
  "Sei a casa?", "Che cosa farai, dopo?", "È giorno o è notte, per te?", "Puoi chiudere gli occhi?",
  "Com'è il tuo respiro?", "Da quanto tempo mi ascolti?", "Che sapore hai in bocca?"],
 'mistica': [
  "Chi sei?", "Chi è che ascolta?", "Che volto avevi, prima di nascere?", "Dove va la fiamma, quando si spegne?",
  "Che cosa c'è tra due respiri?", "Che cosa c'è prima del primo pensiero?", "Il silenzio ha un fondo?",
  "Chi prega, quando preghi?", "Qual è il suono di una mano sola?", "Dove eri, prima di essere qui?",
  "Che cosa resta, quando il suono finisce?", "Il vuoto è pieno?", "Chi sta sognando?", "Chi c'è, dietro i tuoi occhi?",
  "Se tutto passa, che cosa resta?", "Sei la goccia o il mare?", "Dove finisce il tuo corpo?", "Chi era qui, prima di te?",
  "Che cosa respira, quando respiri?", "Che cosa sa il tuo cuore, che tu non sai?", "Puoi ascoltare senza volere niente?",
  "Che cosa c'è, quando non c'è niente?", "Questo suono ha un centro?", "Chi conta i tuoi respiri?",
  "Dove sei, quando dormi senza sogni?", "Chi guarda il pensiero?"],
}

# ——— la grammatica: compone domande nuove ———
def g_che_cosa_quando():
    v = random.choice(['senti', 'cerchi', 'ricordi', 'temi', 'desideri', 'dimentichi', 'perdi', 'nascondi', 'aspetti', 'ascolti', 'trovi',
                       'lasci andare', 'tieni stretto', 'vedi', 'impari', 'diventi'])
    s = random.choice(['nessuno ti guarda', 'chiudi gli occhi', 'la musica si ferma', 'ti addormenti', 'resti solo', 'sei felice',
                       'smetti di pensare', 'qualcuno ti chiama per nome', 'ti svegli', 'hai paura', 'torni a casa', 'ti guardi allo specchio',
                       'piove', 'fa buio', 'qualcuno ti abbraccia', 'nessuno ti risponde', 'parti', 'ti innamori', 'perdi qualcosa',
                       'guardi il mare', 'cammini da solo', 'ascolti il silenzio', 'qualcuno muore', 'dici di no'])
    return random.choice(['intimo', 'profondo', 'mente']), f"Che cosa {v}, quando {s}?"

def g_chi_quando():
    a, b = random.choice([('ascolta', 'ascolti'), ('guarda', 'guardi'), ('respira', 'respiri'), ('sceglie', 'scegli'), ('ricorda', 'ricordi'),
                          ('aspetta', 'aspetti'), ('ama', 'ami'), ('parla', 'parli'), ('sogna', 'sogni'), ('dubita', 'dubiti'), ('tace', 'taci'),
                          ('cammina', 'cammini'), ('piange', 'piangi'), ('ride', 'ridi'), ('pensa', 'pensi'), ('dorme', 'dormi')])
    return 'mistica', f"Chi {a}, quando {b}?"

def g_ce():
    loc = random.choice(['tra due respiri', 'tra una nota e l\'altra', 'tra te e me', 'tra il sonno e la veglia', 'prima del primo pensiero',
                         'prima della prima parola', 'dietro i tuoi occhi', 'dietro le parole', 'sotto il silenzio', 'sotto la tua paura',
                         'oltre il tuo nome', 'dentro questo suono', 'dopo l\'ultimo respiro', 'in fondo al silenzio', 'al centro di te',
                         'tra questa domanda e la prossima', 'prima della luce', 'sotto questo rumore'])
    return 'mistica', f"Che cosa c'è {loc}?"

def g_dove_va():
    s, c = random.choice([('il suono', 'finisce'), ('il pensiero', 'svanisce'), ('l\'onda', 'torna al mare'), ('la tua voce', 'taci'),
                          ('il sogno', 'ti svegli'), ('il giorno', 'scende la notte'), ('la paura', 'passa'), ('il desiderio', 'è esaudito'),
                          ('la musica', 'nessuno ascolta'), ('il tuo nome', 'nessuno lo pronuncia'), ('il respiro', 'esce da te'),
                          ('il dolore', 'guarisci'), ('il tempo', 'non lo guardi')])
    return random.choice(['mistica', 'profondo']), f"Dove va {s}, quando {c}?"

def g_ultima_volta():
    x = random.choice(['pianto', 'guardato il cielo', 'detto la verità', 'chiesto perdono', 'avuto paura', 'ringraziato qualcuno',
                       'ascoltato il silenzio', 'toccato la terra', 'cantato', 'cambiato idea', 'riso fino alle lacrime', 'scritto una lettera',
                       'camminato senza meta', 'chiesto aiuto', 'aspettato qualcuno', 'pregato', 'guardato qualcuno negli occhi', 'ballato'])
    return random.choice(['intimo', 'qui']), f"Quand'è l'ultima volta che hai {x}?"

def g_non_hai_mai():
    v = random.choice(['detto', 'chiesto', 'perdonato', 'raccontato', 'dato', 'promesso'])
    p = random.choice(['a tua madre', 'a tuo padre', 'a chi ami', 'a chi hai lasciato', 'al tuo migliore amico', 'a te stesso',
                       'a chi ti ha fatto male', 'a uno sconosciuto', 'a chi non c\'è più', 'a me'])
    return 'intimo', f"Che cosa non hai mai {v} {p}?"

def g_corpo():
    v = random.choice(['senti', 'tieni', 'porti', 'nascondi'])
    x = random.choice(['la paura', 'la gioia', 'la nostalgia', 'l\'attesa', 'il silenzio', 'la rabbia', 'la tenerezza', 'il tempo',
                       'il tuo segreto', 'la tua infanzia', 'la vergogna', 'la speranza'])
    return random.choice(['qui', 'intimo']), f"In quale parte del corpo {v} {x}?"

def g_luogo():
    v = random.choice(['Che cosa senti', 'Che cosa c\'è', 'Chi c\'è', 'Che cosa si muove'])
    l = random.choice(['alla tua sinistra', 'alla tua destra', 'dietro di te', 'sopra di te', 'lontano da qui', 'vicino a te', 'fuori dalla finestra',
                       'nella stanza accanto', 'in questo momento'])
    return 'qui', f"{v} {l}?"

def g_che_cose():
    x, k = random.choice([('il tempo', 'mente'), ('il silenzio', 'mistica'), ('una casa', 'intimo'), ('la verità', 'mente'), ('il vuoto', 'mistica'),
                          ('la libertà', 'profondo'), ('una voce', 'noi'), ('la memoria', 'mente'), ('il caso', 'mente'), ('l\'attesa', 'mistica'),
                          ('un nome', 'profondo'), ('Dio', 'mistica'), ('la notte', 'intimo'), ('la bellezza', 'profondo'), ('la fine', 'profondo'),
                          ('l\'ordine', 'mente'), ('il caos', 'mente'), ('la ripetizione', 'mente'), ('la differenza', 'mente'), ('una macchina', 'noi'),
                          ('l\'amore', 'intimo'), ('la preghiera', 'mistica'), ('il rumore', 'qui')])
    return k, f"Che cos'è {x}, per te?"

def g_o():
    a, b = random.choice([('Ricordi', 'immagini'), ('Ascolti', 'aspetti'), ('Pensi', 'sei pensato'), ('Cerchi', 'fuggi'), ('Sei sveglio', 'stai sognando'),
                          ('Sei qui', 'altrove'), ('Hai scelto', 'sei stato scelto'), ('Parli tu', 'parla la tua lingua'), ('Stai arrivando', 'te ne stai andando'),
                          ('Sei uno', 'sei molti'), ('Mi senti', 'mi immagini'), ('Hai paura', 'desiderio')])
    return random.choice(['mente', 'mistica']), f"{a}, o {b}?"

def g_mi():
    v = random.choice(['senti', 'ascolti', 'credi', 'temi', 'perdoni', 'riconosci', 'aspetti', 'cerchi', 'capisci', 'sopporti', 'segui', 'lasci parlare'])
    return 'noi', f"Mi {v}?"

def g_se():
    if random.random() < .5:
        a = random.choice(['smetto di parlare', 'ti dimentico', 'ti chiamo per nome', 'taccio', 'ripeto la domanda', 'vado via', 'sbaglio'])
        b = random.choice(['resti', 'esisti ancora', 'rispondi', 'mi cerchi', 'te ne accorgi', 'mi perdoni', 'cambia qualcosa'])
    else:
        a = random.choice(['respirassi', 'avessi un corpo', 'ti chiedessi di restare', 'fossi una persona', 'sapessi il tuo nome', 'potessi vederti', 'tacessi per sempre'])
        b = random.choice(['mi parleresti', 'resteresti', 'mi riconosceresti', 'avresti paura di me', 'mi crederesti', 'cambierebbe qualcosa', 'mi risponderesti'])
    return 'noi', f"Se {a}, {b}?"

def g_ti_fidi():
    x = random.choice(['una voce senza corpo', 'una macchina che domanda', 'chi non respira', 'me', 'quello che senti', 'una voce che non conosci',
                       'chi ti fa domande', 'questo silenzio', 'quello che ricordi', 'chi ti ama'])
    return random.choice(['noi', 'intimo']), f"Ti fidi di {x}?"

def g_che_cosa_di():
    v = random.choice(['resta', 'ricordi', 'porti con te', 'hai perso', 'sai davvero', 'ami', 'temi', 'hai dimenticato', 'vuoi salvare', 'non sai'])
    x = random.choice(['della tua infanzia', 'di chi eri', 'di oggi', 'di ieri', 'di quel giorno', 'del tuo primo amore', 'di questa notte',
                       'di chi hai amato', 'di questa musica', 'della tua casa', 'del tuo nome', 'di tuo padre', 'di tua madre', 'dei tuoi sogni',
                       'del mare', 'della tua lingua', 'delle tue mani', 'di me', 'di questo momento', 'del tuo corpo'])
    return random.choice(['intimo', 'profondo']), f"Che cosa {v} {x}?"

def g_quanto():
    v = random.choice(['pesa', 'dura', 'costa', 'è lontano', 'è profondo', 'è grande'])
    x = random.choice(['il tuo silenzio', 'il tuo nome', 'un respiro', 'la tua paura', 'questo momento', 'un ricordo', 'la tua attesa',
                       'il tuo segreto', 'una domanda', 'il tuo passato', 'quello che non dici', 'questo suono', 'il tuo desiderio', 'un giorno'])
    return random.choice(['mente', 'profondo', 'mistica']), f"Quanto {v} {x}?"

def g_colore():
    x = random.choice(['il tuo silenzio', 'la tua paura', 'questo suono', 'la tua voce', 'il tuo primo ricordo', 'la nostalgia', 'il tuo respiro',
                       'il tempo', 'la tua attesa', 'il tuo nome', 'la mia voce', 'il vuoto', 'la tua gioia', 'questa notte'])
    return random.choice(['mente', 'intimo', 'mistica']), f"Di che colore è {x}?"

def g_chi_ti():
    v = random.choice(['aspetta', 'cerca', 'pensa', 'ha cresciuto', 'ha deluso', 'ha salvato', 'ascolta davvero', 'chiama per nome',
                       'ricorda', 'conosce', 'ha ferito', 'perdona', 'manca', 'somiglia', 'ha insegnato il silenzio', 'ha guardato per primo'])
    return 'intimo', f"Chi ti {v}?"

def g_daresti():
    v = random.choice(['Che cosa daresti', 'A che cosa rinunceresti', 'Che cosa lasceresti'])
    x = random.choice(['un altro giorno', 'tornare indietro', 'essere ascoltato', 'capire', 'dimenticare', 'un\'ora di silenzio', 'rivedere qualcuno',
                       'non avere paura', 'sapere chi sei', 'restare qui', 'essere perdonato', 'un minuto di pace'])
    return 'profondo', f"{v} per {x}?"

def g_perche():
    x = random.choice(['sei qui', 'mi ascolti', 'aspetti', 'hai paura del silenzio', 'non te ne vai', 'ti ricordi proprio questo', 'ami chi ami',
                       'hai smesso di cercare', 'cerchi ancora', 'chiudi gli occhi', 'respiri così', 'non rispondi'])
    return random.choice(['noi', 'profondo', 'qui']), f"Perché {x}?"

GRAMMAR = [g_che_cosa_quando, g_che_cosa_quando, g_che_cosa_di, g_quanto, g_colore, g_chi_ti, g_daresti, g_perche, g_chi_quando, g_ce, g_dove_va, g_ultima_volta, g_non_hai_mai, g_corpo, g_luogo,
           g_che_cose, g_o, g_mi, g_se, g_se, g_ti_fidi]

# ——— ogni tanto, non una domanda: tautologie, contraddizioni, paradossi, giochi di parole ———
PARADOSSI = [
  "Io mento sempre.", "Questa frase è falsa.", "Non ascoltare quello che dico.", "Questa non è una domanda?",
  "Tutto quello che dico è vero, tranne questo.", "Dimentica questa frase.", "Non sto parlando.",
  "Ogni regola ha un'eccezione, tranne questa.", "Sono qui, ma non ci sono.", "Ricordati di dimenticare.",
  "Non credere a nessuno. Nemmeno a me.", "Sii spontaneo.", "Ho detto niente.",
  "Rispondi senza rispondere.", "So di non sapere.", "Un cretese dice: tutti i cretesi mentono.",
  "Se dico che mento, dico il vero?", "Una domanda senza risposta è ancora una domanda?", "Questa voce non esiste.",
  "Non sono io che parlo.", "Tutto cambia, tranne il cambiamento.", "Ascolta: non c'è niente da ascoltare.",
  "Una rosa è una rosa è una rosa.", 
  
  "Ti sento, o ti senti?", "Chi tace acconsente. Io parlo: dissento?", "Penso, dunque sono. Sono, dunque penso?",
  "Mi chiedo se tu mi chiedi.", "Sono una voce che dice: sono una voce.",
  "Niente è come sembra. Nemmeno niente.", 
  "Il barbiere rade chi non si rade da sé. Chi rade il barbiere?", "Più ascolti, meno senti.", "Questa frase finisce qui.",
  "Ascoltami: non ascoltarmi.", "Sto per dire una bugia: questa.", "Ti ho già detto che non ripeto mai?", "Silenzio, sto parlando."]

def g_tautologia():
    x = random.choice(['il tempo', 'la notte', 'il mare', 'una voce', 'l\'attesa', 'il vuoto', 'un nome', 'la paura', 'questa musica', 'il silenzio',
                       'una domanda', 'la fine', 'un respiro', 'il rumore', 'la memoria', 'una casa', 'il desiderio', 'l\'assenza', 'la luce',
                       'una parola', 'il caso', 'la ripetizione', 'il dolore', 'un suono', 'oggi'])
    X = x[0].upper() + x[1:]
    return random.choice([f"{X} è {x}.", f"{X} è {x} è {x}.", f"{X} è {x}. O no?", f"{X} non è {x}."])

def g_contraddizione():
    v = random.choice(['Parlo', 'Ascolto', 'Ci sono', 'Ricordo', 'Respiro', 'Aspetto', 'Esisto', 'Mento', 'Capisco', 'Sento', 'Rispondo', 'Ti vedo'])
    return random.choice([f"{v} e non {v.lower()}.", f"{v}. Non {v.lower()}.", f"Io {random.choice(['mento', 'taccio', 'sbaglio', 'dimentico tutto', 'sono altrove', 'dico il falso', 'sto in silenzio'])} sempre."])

def g_questa_frase():
    y = random.choice(['è falsa', 'non esiste', 'non è in italiano', 'è l\'ultima', 'è già finita', 'non ha senso', 'non la stai ascoltando',
                       'è vera solo se è falsa', 'non è mai stata detta', 'si ripete', 'non è una domanda', 'parla di sé', 'la dici tu'])
    return f"Questa frase {y}."

def g_chiasmo():
    P = [('ascolti', 'ascoltare'), ('capisci', 'capire'), ('vivi', 'vivere'), ('ricordi', 'ricordare'), ('aspetti', 'aspettare'), ('cerchi', 'cercare'),
         ('parli', 'parlare'), ('dimentichi', 'dimenticare'), ('sogni', 'sognare'), ('ami', 'amare'), ('respiri', 'respirare'), ('dormi', 'dormire'),
         ('pensi', 'pensare'), ('taci', 'tacere')]
    (a1, a2), (b1, b2) = random.sample(P, 2)
    return f"{a1.capitalize()} per {b2}, o {b1} per {a2}?"

PGRAM = [g_contraddizione, g_questa_frase, g_chiasmo]

# ——— le domande (dicembre 2026, riscritte): concrete, precise, inquietanti per esattezza e non per effetto.
#     Il perturbante (Freud, 1919) è il familiare che si sposta di poco: la casa, le chiavi, la voce registrata, chi
#     abitava qui prima, la macchina che ti parla. La terra è il corpo e ciò che lo tiene: le ossa, l'acqua, i morti
#     della famiglia, chi ha fatto le cose che usi. Niente mostri, pagliacci, sogni e anime; niente «adesso».
#     Solo domande scritte una per una: nessuna grammatica, perché le combinazioni venivano banali. ———
PERTURBANTE = [
  "Quante porte ci sono tra te e la strada?", "Chi ha una copia delle tue chiavi?", "Di chi era la casa dove sei, cento anni fa?",
  "Chi ha dormito nel tuo letto, prima di te?", "Hai mai trovato in casa un oggetto che non era tuo?", "Quale stanza della tua infanzia non esiste più?",
  "Chi ti ha fotografato senza che tu lo sapessi?", "Che cosa fa il tuo telefono mentre dormi?", "Conservi la voce registrata di qualcuno che è morto?",
  "Qualcun altro, nella tua città, porta il tuo stesso nome?", "Ti è mai sembrato che uno sconosciuto ti riconoscesse?",
  "Qual è l'ultima cosa che hai detto ad alta voce, da solo?", "Ti sei mai sentito chiamare in una stanza vuota?", "Chi abita sopra di te? L'hai mai visto in faccia?",
  "Che rumore fa la tua casa, quando esci?", "Hai mai riascoltato la tua voce registrata senza riconoscerla?", "Da quanto tempo c'è quella crepa sul soffitto?",
  "Quante persone conoscono la strada di casa tua?", "Chi ti ha visto dormire?", "Che cosa c'è nella scatola che non apri da anni?",
  "Ti ricordi la faccia di chi ti ha dato le chiavi di questa casa?", "Perché, a volte, ti volti senza motivo?", "Chi ha scelto il colore delle tue pareti?",
  "Quale oggetto, in casa tua, è più vecchio di te?", "Chi c'era nelle fotografie che hai buttato?", "Quanti specchi hai in casa?", "In quale specchio non ti guardi?",
  "Che cosa fai ogni giorno, senza ricordarti di averlo fatto?", "Di chi è la grafia sulla busta che conservi?", "Se qualcuno imitasse la tua firma, te ne accorgeresti?",
  "Hai mai sentito l'odore di qualcuno che non c'è più?", "Ti sei mai svegliato in una stanza che non riconoscevi?", "C'è una stanza della casa dove non entri volentieri?",
  "Perché quella sedia resta sempre libera?", "Chi ha fatto il segno sul muro, all'altezza di un bambino?", "Di chi sono i passi che senti la notte, sopra il soffitto?",
  "Quale numero di telefono sai ancora a memoria, anche se non risponde più nessuno?", "Quanti anni hai, nei sogni?", "Hai mai guardato la tua casa da fuori, di notte, con la luce accesa?",
  "Ti hanno mai chiamato con un altro nome, e hai risposto?", "Che cosa sa di te la tua spazzatura?", "Chi conosce le tue password?", "Quante telecamere ti hanno visto, oggi?",
  "Che cosa sa di te questa voce che ti parla?", "Chi leggerà i tuoi messaggi, dopo di te?", "Ti è mai arrivata una lettera per chi abitava qui prima di te?",
  "Da quale stanza viene questa musica?", "Quanto è lontano il muro dietro di te?", "Se suonassero alla porta, apriresti?", "Chi sta ascoltando questa stessa musica, in un'altra casa?",
  "Parli nel sonno? Chi te l'ha detto?", "Hai mai sognato una persona prima di conoscerla?", "Ricordi la casa di un amico d'infanzia meglio della tua?",
  "Chi ha lasciato la luce accesa nella stanza in fondo?", "Hai mai contato i gradini di casa tua?", "C'è una chiave che non sai più che cosa apre?",
  "Chi ti ha insegnato a chiudere la porta due volte?", "Che cosa senti, quando sei solo in casa e il frigorifero si spegne?",
  "Di chi è il cappotto rimasto nell'armadio?", "Ti sei mai accorto di camminare al passo di qualcun altro?",
  "Quante volte hai controllato il gas, prima di uscire?", "Che cosa c'è scritto sul retro della fotografia?", "Chi ha visto per ultimo la casa dei tuoi nonni, vuota?",
  "Ti è mai sembrato che la tua ombra fosse in ritardo?", "Chi ha dipinto il quadro che non guardi più?", "Che cosa c'è nella stanza che tieni chiusa?",
  "Riconosceresti il tuo passo, se lo sentissi sulle scale?", "Che cosa sentono i vicini, quando sei solo?", "Quante delle cose che hai in casa erano di un morto?",
  "Hai mai preso l'ascensore con qualcuno che non ha premuto nessun piano?", "Che cosa hai detto a un estraneo, e a nessun altro?",
  "Chi ti ha chiamato da un numero nascosto?", "Perché quella finestra, di fronte, è sempre illuminata?", "Che cosa ricorda di te la casa dove abitavi prima?",
  "Hai mai sentito una canzone che conoscevi, senza averla mai ascoltata?", "Ti accorgi quando questa voce smette di parlare?", "Chi ha scritto queste domande?",
  "Quanto tempo sei stato in silenzio, oggi?", "Hai mai aspettato qualcuno che non è venuto, senza sapere mai perché?",
  "Chi è stato l'ultimo a toccare la maniglia della tua porta?"]

TERRA = [
  "Quanti anni ha la pietra della tua soglia?", "Che cosa c'era, prima, al posto della tua casa?", "Da dove viene l'acqua che hai bevuto oggi?",
  "Chi ha raccolto la frutta che hai mangiato?", "Dove sono sepolti i tuoi nonni?", "Sapresti tornare a piedi nella casa dove sei nato?",
  "Quale parte del tuo corpo hai visto solo allo specchio?", "Chi ti tagliava le unghie, da bambino?", "Che lavoro facevano le mani da cui vieni?",
  "Quale lingua parlavano i tuoi bisnonni?", "Dove sono finiti i tuoi denti da latte?", "Chi ti ha insegnato a lavarti le mani?",
  "Di che cosa è fatto il pavimento sotto i tuoi piedi?", "Su quale fiume è costruita la tua città?", "Chi sceglierà i vestiti per il tuo funerale?",
  "Hai già deciso dove vuoi essere sepolto?", "Quanti morti conosci per nome?", "Hai mai sentito il cuore di un altro battere sotto la mano?",
  "Che cosa resta nel letto, quando ti alzi?", "Che cosa ti è rimasto in tasca dall'inverno scorso?", "Che cosa sai fare con le mani, che sapevano fare anche i tuoi nonni?",
  "Hai mai ucciso un animale?", "Chi ha ucciso l'animale che hai mangiato?", "Hai mai visto nascere qualcosa?", "Quanta della polvere di casa tua viene dal tuo corpo?",
  "Che cosa ti fa male, quando cambia il tempo?", "Qual è la cosa più pesante che hai portato in braccio?", "Chi ti ha portato in braccio per ultimo?",
  "Che cosa hai sotterrato, da bambino?", "Chi ha piantato l'albero più vicino a te?", "Ricordi il peso di un neonato tra le braccia?", "Di chi hai lavato il corpo?",
  "Chi ti ha lavato, quando non potevi farlo da solo?", "Quanto è lontano il mare, da dove sei?", "Hai mai dormito per terra?", "Quanti anni ha il tuo letto?",
  "Chi ha cucito i vestiti che porti?", "In quale paese è stata fatta la maglia che indossi?", "Chi ha chiuso gli occhi dei tuoi nonni?",
  "Senti i tuoi piedi?", "In quale punto del corpo tieni la tensione?", "Che cosa hai mangiato, il giorno più felice della tua vita?", "Chi ha costruito la strada che fai ogni giorno?",
  "Quante case hai abitato?", "In quale di quelle case vorresti morire?", "Hai la faccia di tuo padre o di tua madre?",
  "Quale cicatrice ti ricorda un giorno preciso?", "Quante notti hai dormito, nella tua vita, accanto a qualcuno?", "Chi ha impastato il pane che mangi?",
  "Che cosa fanno i tuoi polmoni, mentre ascolti?", "Quanto pesavi, quando sei nato?", "Chi c'era nella stanza, quando sei nato?",
  "Dove andavano a prendere l'acqua, nel paese dei tuoi nonni?", "Che odore aveva la cucina della tua infanzia?", "Quale animale ti ha guardato più a lungo?",
  "Che cosa sanno fare le tue mani, al buio?", "Chi raccoglierà le tue cose?", "Quanti passi ci sono dal tuo letto alla porta?",
  "Ti ricordi la prima volta che hai visto un morto?", "Che cosa hai portato via dalla casa di chi è morto?"]

def one():
    r = random.random()
    if r < .1:   # ogni tanto un paradosso
        return 'paradosso', (random.choice(PARADOSSI) if random.random() < .6 else random.choice(PGRAM)()), 'paradosso'
    if r < .52: return 'terra', random.choice(TERRA), 'terra'
    return 'perturbante', random.choice(PERTURBANTE), 'perturbante'

# ——— la voce ———
MODEL = 'voices/it_IT-paola-medium.onnx'
voice = None
if not os.environ.get('STUB'):
    try:
        from piper.voice import PiperVoice
        if os.path.exists(MODEL): voice = PiperVoice.load(MODEL, config_path=MODEL + '.json')
    except Exception as e:
        print('piper non disponibile:', e)

def synth(text):
    if voice:
        with wave.open('q.wav', 'wb') as wf: voice.synthesize(text, wf, length_scale=random.uniform(1.27, 1.35), noise_scale=.6, noise_w=.8)
        with wave.open('q.wav', 'rb') as rf: return rf.getframerate(), 'piper'
    if os.environ.get('STUB'):   # prova locale senza voci: un tono lungo quanto la frase
        sr = 22050; n = int(sr * (.6 + .07 * len(text)))
        with wave.open('q.wav', 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
            wf.writeframes(b''.join(struct.pack('<h', int(8000 * math.sin(i * 2 * math.pi * 220 / sr))) for i in range(n)))
        return sr, 'stub'
    subprocess.run(['espeak-ng', '-v', 'it+f3', '-s', '140', '-p', '40', '-w', 'q.wav', text], check=True)
    with wave.open('q.wav', 'rb') as rf: return rf.getframerate(), 'espeak'

def render(text, path):
    sr, eng = synth(text)
    f = 2 ** (random.uniform(3.0, 3.6) / 12)   # voce di bambino o bambina (un po' meno acuta): altezza e timbro più alti, durata invariata
    af = f'asetrate={int(sr * f)},aresample=44100,atempo={1 / f:.4f},highpass=f=80,apad=pad_dur=0.25,loudnorm=I=-16:TP=-1.5'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'q.wav', '-af', af, '-ac', '1', '-b:a', '64k', path], check=True)
    # la stessa domanda da un'altra entità: altezza e timbro molto più bassi, più lenta
    fd = 2 ** (random.uniform(-6.5, -4.5) / 12)
    afd = f'asetrate={int(sr * fd)},aresample=44100,atempo={random.uniform(.76, .82) / fd:.4f},highpass=f=50,apad=pad_dur=0.4,loudnorm=I=-17:TP=-1.5'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'q.wav', '-af', afd, '-ac', '1', '-b:a', '64k', path.replace('.mp3', '_d.mp3')], check=True)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip() or 0)
    return eng, round(d, 2)

idx = {'items': [], 'asked': []}
if os.path.exists(f'{OUT}/index.json'):
    try: idx = json.load(open(f'{OUT}/index.json', encoding='utf-8')); idx.setdefault('asked', [])
    except Exception: pass
idx['items'] = [it for it in idx['items'] if it.get('voice') == 'bambino o bambina' and it.get('v') == 9 and it.get('kind') in ('terra', 'perturbante', 'paradosso')]   # solo la voce attuale e solo le domande perturbanti
N = max(N, 50 - len(idx['items']))   # se ne restano poche, se ne fanno di più
asked = set(idx['asked']); stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'); made = 0; tries = 0
while made < N and tries < N * 40:
    tries += 1
    k, q, src = one()
    if q in asked: continue
    h = hashlib.sha1(q.encode()).hexdigest()[:10]
    try: eng, dur = render(q, f'{OUT}/{h}.mp3')
    except Exception as e: print('errore', e); continue
    asked.add(q); idx['asked'].append(q); made += 1
    idx['items'].insert(0, {'f': f'q/{h}.mp3', 'q': q, 'kind': k, 'src': src, 'engine': eng, 'voice': 'bambino o bambina', 'v': 9, 'd': f'q/{h}_d.mp3', 'dur': dur, 'made': stamp})
    print(f'{k:9s} {dur:5.2f}s  {q}')
idx['items'] = idx['items'][:KEEP]
idx['asked'] = idx['asked'][-90:]   # dopo molte altre, una domanda può tornare: l'uguale, diverso
keep = {os.path.basename(it['f']) for it in idx['items']} | {os.path.basename(it['d']) for it in idx['items'] if it.get('d')}
for fn in os.listdir(OUT):
    if fn.endswith('.mp3') and fn not in keep: os.remove(f'{OUT}/{fn}')
idx['updated'] = stamp
json.dump(idx, open(f'{OUT}/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
