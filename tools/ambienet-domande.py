#!/usr/bin/env python3
"""AMBIENET — le domande.
Una voce di macchina fa domande a chi ascolta: sull'intelletto, sull'intimità, sul profondo, sul rapporto tra la
voce e chi la ascolta, su dove si è, e domande di mistica. Domande che non hanno ancora una risposta: i problemi aperti della matematica e della fisica (dicembre 2026). Una domanda già fatta non torna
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

# ——— le domande (dicembre 2026, terza versione): domande che non hanno ancora una risposta. Problemi aperti della
#     matematica e della fisica (e dell'astronomia), scritti come domande semplici; sullo schermo, accanto, il nome del
#     problema. Solo problemi ancora aperti alla fine del 2026: niente di già risolto (Poincaré, Fermat, Keplero, il divano…). ———
MATEMATICA = [
  ("Gli zeri della funzione zeta di Riemann stanno tutti sulla stessa retta?", "Ipotesi di Riemann, 1859"),
  ("Ogni numero pari maggiore di due è la somma di due numeri primi?", "Congettura di Goldbach, 1742"),
  ("I numeri primi gemelli sono infiniti?", "Congettura dei primi gemelli"),
  ("Dimezzando i numeri pari e triplicando i dispari più uno, si arriva sempre a uno?", "Congettura di Collatz, 1937"),
  ("Esiste un numero perfetto dispari?", "Numeri perfetti dispari"),
  ("I numeri perfetti sono infiniti?", "Numeri perfetti"),
  ("I numeri primi di Mersenne sono infiniti?", "Primi di Mersenne"),
  ("Tra due quadrati consecutivi c'è sempre un numero primo?", "Congettura di Legendre"),
  ("Esistono infiniti numeri primi uguali a un quadrato più uno?", "Quarto problema di Landau, 1912"),
  ("Nelle cifre di pi greco ogni sequenza compare con la stessa frequenza?", "Normalità di pi greco"),
  ("Pi greco più e è un numero irrazionale?", "Irrazionalità di π + e"),
  ("Pi greco elevato a pi greco è un numero irrazionale?", "Irrazionalità di π^π"),
  ("La costante di Eulero-Mascheroni è un numero irrazionale?", "Costante di Eulero-Mascheroni"),
  ("La costante di Catalan è un numero irrazionale?", "Costante di Catalan"),
  ("Zeta di cinque è un numero irrazionale?", "Irrazionalità di ζ(5)"),
  ("Le cifre della radice di due sono distribuite in modo uniforme?", "Normalità di √2"),
  ("Ogni problema la cui soluzione si verifica in fretta si può anche risolvere in fretta?", "P contro NP, 1971"),
  ("Le equazioni dei fluidi hanno sempre soluzioni lisce, in tre dimensioni?", "Navier-Stokes, problema del millennio"),
  ("La teoria quantistica di Yang-Mills ha davvero un salto di massa?", "Yang-Mills, problema del millennio"),
  ("Il rango di una curva ellittica si legge nella sua funzione L?", "Congettura di Birch e Swinnerton-Dyer"),
  ("Ogni classe di Hodge è una combinazione di cicli algebrici?", "Congettura di Hodge"),
  ("Quanti colori servono per colorare il piano, se due punti a distanza uno devono avere colori diversi?", "Problema di Hadwiger-Nelson, 1950"),
  ("Ogni curva chiusa del piano contiene i quattro vertici di un quadrato?", "Problema del quadrato inscritto, Toeplitz 1911"),
  ("Esiste un mattone perfetto, con spigoli e diagonali tutti interi?", "Cuboide perfetto"),
  ("Una famiglia di insiemi chiusa per unione ha sempre un elemento che sta in almeno metà degli insiemi?", "Congettura di Frankl, 1979"),
  ("Qual è il gruppo più piccolo in cui ci sono sempre cinque amici o cinque sconosciuti?", "Numero di Ramsey R(5,5)"),
  ("Quanto vale il sesto castoro indaffarato?", "Busy beaver BB(6)"),
  ("Quanti punti servono perché sette di loro formino sempre un poligono convesso?", "Problema del lieto fine, Erdős-Szekeres"),
  ("Se tanti corridori girano in tondo a velocità diverse, ognuno resta prima o poi da solo?", "Congettura del corridore solitario"),
  ("Esiste una matrice di Hadamard di ogni ordine multiplo di quattro?", "Congettura di Hadamard"),
  ("Ogni frazione quattro su n è la somma di tre frazioni con numeratore uno?", "Congettura di Erdős-Straus, 1948"),
  ("Un polinomio con jacobiano costante è sempre invertibile?", "Congettura jacobiana, 1939"),
  ("Ogni operatore su uno spazio di Hilbert lascia fermo un sottospazio?", "Problema del sottospazio invariante"),
  ("Qual è il modo più fitto di impilare sfere in quattro dimensioni?", "Impacchettamento di sfere"),
  ("Quante sfere uguali possono toccarne una, in cinque dimensioni?", "Numero di bacio in dimensione 5"),
  ("I numeri primi di Fibonacci sono infiniti?", "Primi di Fibonacci"),
  ("I numeri primi palindromi sono infiniti?", "Primi palindromi"),
  ("I numeri primi di Sophie Germain sono infiniti?", "Primi di Sophie Germain"),
  ("I numeri primi di Wieferich sono infiniti? Se ne conoscono soltanto due.", "Primi di Wieferich"),
  ("I numeri primi di Wilson sono infiniti? Se ne conoscono soltanto tre.", "Primi di Wilson"),
  ("I numeri primi regolari sono infiniti?", "Primi regolari, Kummer"),
  ("Ogni intero che non lascia resto quattro o cinque diviso nove è somma di tre cubi?", "Somme di tre cubi"),
  ("Le differenze ripetute tra numeri primi cominciano sempre con uno?", "Congettura di Gilbreath"),
  ("Si può decidere in fretta se un nodo si può sciogliere?", "Problema del riconoscimento del nodo banale"),
  ("Si può decidere in fretta se due grafi sono lo stesso grafo?", "Isomorfismo di grafi"),
  ("Esiste un grafo di Moore di grado cinquantasette?", "Grafi di Moore"),
  ("Esiste un modo di moltiplicare due matrici in tempo quadratico?", "Esponente della moltiplicazione di matrici"),
  ("Nella successione di Kolakoski ci sono tanti uno quanti due?", "Successione di Kolakoski"),
  ("Esiste un fattoriale più uno che sia un quadrato, oltre quelli di quattro, cinque e sette?", "Problema di Brocard"),
  ("In ogni triangolo ottuso una palla da biliardo può tornare al punto di partenza?", "Orbite periodiche nei biliardi triangolari"),
  ("Esiste un numero composto n per cui il totiente di n divide n meno uno?", "Problema del totiente di Lehmer, 1932"),
  ("La distanza tra le radici di due primi consecutivi è sempre minore di uno?", "Congettura di Andrica"),
  ("Quanto può essere lungo il vuoto tra due numeri primi?", "Congettura di Cramér, 1936"),
  ("Se la somma degli inversi di un insieme diverge, ci sono progressioni lunghe quanto si vuole?", "Congettura di Erdős sulle progressioni aritmetiche"),
  ("Sommando al centonovantasei il suo rovescio, si arriva mai a un palindromo?", "Il numero 196"),
  ("Esiste un quadrato magico tre per tre fatto solo di quadrati perfetti?", "Quadrato magico di quadrati"),
  ("La congettura di Poincaré liscia, in quattro dimensioni, è vera?", "Poincaré liscia in dimensione 4"),
  ("La sfera a sei dimensioni ha una struttura complessa?", "Struttura complessa su S⁶"),
  ("Esiste un polinomio con misura di Mahler più piccola di quello di Lehmer?", "Problema di Lehmer, 1933"),
  ("Ogni grafo che richiede k colori contiene il grafo completo con k vertici come minore?", "Congettura di Hadwiger, 1943"),
  ("Ogni albero ha un'etichettatura graziosa?", "Congettura degli alberi graziosi"),
  ("Esistono coppie di numeri amicabili, uno pari e uno dispari?", "Numeri amicabili"),
  ("Le coppie di numeri amicabili sono infinite?", "Numeri amicabili"),
  ("Il numero dieci è un numero solitario?", "Numeri solitari"),
  ("Esistono altri primi di Fermat, oltre ai cinque che conosciamo?", "Primi di Fermat"),
  ("Esiste un algoritmo che fattorizza ogni numero in tempo polinomiale, su un computer normale?", "Fattorizzazione degli interi"),
  ("La somma degli inversi dei primi gemelli è un numero irrazionale?", "Costante di Brun"),
]
FISICA = [
  ("Che cos'è la materia oscura?", "Materia oscura"),
  ("Che cos'è l'energia oscura?", "Energia oscura"),
  ("Perché nell'universo c'è più materia che antimateria?", "Asimmetria barionica"),
  ("Come si conciliano la gravità e la meccanica quantistica?", "Gravità quantistica"),
  ("Che fine fa l'informazione che cade in un buco nero?", "Paradosso dell'informazione, Hawking 1976"),
  ("Che cosa c'è davvero al centro di un buco nero?", "Singolarità"),
  ("Perché la costante cosmologica è così piccola?", "Problema della costante cosmologica"),
  ("Perché la gravità è così debole rispetto alle altre forze?", "Problema della gerarchia"),
  ("Perché le particelle esistono in tre famiglie, e non in due o in quattro?", "Generazioni della materia"),
  ("Da dove viene la massa dei neutrini?", "Massa dei neutrini"),
  ("Il neutrino è l'antiparticella di se stesso?", "Neutrino di Majorana"),
  ("Quale dei tre neutrini pesa di più?", "Gerarchia di massa dei neutrini"),
  ("Il protone, prima o poi, decade?", "Decadimento del protone"),
  ("Esistono i monopoli magnetici?", "Monopoli magnetici, Dirac 1931"),
  ("Esiste il gravitone?", "Gravitone"),
  ("Perché la forza forte rispetta la simmetria CP, quando potrebbe non farlo?", "Problema CP forte"),
  ("Esistono gli assioni?", "Assioni"),
  ("Esistono neutrini sterili?", "Neutrini sterili"),
  ("Che cosa ha acceso l'inflazione, nei primi istanti dell'universo?", "Inflazione cosmica"),
  ("C'era qualcosa prima del Big Bang?", "Origine dell'universo"),
  ("L'universo è finito o infinito?", "Forma dell'universo"),
  ("Perché l'universo è cominciato così ordinato?", "Ipotesi del passato, entropia iniziale"),
  ("Perché il tempo va in una sola direzione?", "Freccia del tempo"),
  ("Che cosa succede davvero quando si misura un sistema quantistico?", "Problema della misura"),
  ("Lo spazio-tempo è continuo, o fatto di granelli?", "Struttura dello spazio-tempo"),
  ("Le costanti della natura cambiano nel tempo?", "Variazione delle costanti"),
  ("Perché le costanti della natura hanno proprio questi valori?", "Regolazione fine"),
  ("Perché l'universo sembra espandersi a velocità diverse, secondo come lo misuriamo?", "Tensione di Hubble"),
  ("Perché nelle stelle più antiche c'è meno litio del previsto?", "Problema del litio cosmologico"),
  ("Da dove vengono i raggi cosmici di energia più alta?", "Raggi cosmici di altissima energia"),
  ("Che cosa scalda la corona del Sole a milioni di gradi?", "Riscaldamento della corona solare"),
  ("Come funzionano i superconduttori ad alta temperatura?", "Superconduttività dei cuprati, 1986"),
  ("Come si può descrivere la turbolenza di un fluido?", "Turbolenza"),
  ("Il vetro è un liquido lentissimo o un solido?", "Transizione vetrosa"),
  ("Che cos'è un fulmine globulare?", "Fulmine globulare"),
  ("Da dove vengono i lampi radio veloci?", "Lampi radio veloci, 2007"),
  ("Perché i quark non si trovano mai da soli?", "Confinamento dei quark"),
  ("Quante dimensioni ha davvero lo spazio?", "Dimensioni extra"),
  ("Esistono singolarità nude, senza orizzonte attorno?", "Censura cosmica, Penrose 1969"),
  ("Il vuoto in cui viviamo è stabile, o un giorno cambierà?", "Stabilità del vuoto di Higgs"),
  ("Come hanno fatto le prime galassie a formarsi così presto?", "Galassie primordiali"),
  ("Come sono cresciuti così in fretta i primi buchi neri giganti?", "Buchi neri supermassicci primordiali"),
  ("Che cosa c'è dentro una stella di neutroni?", "Materia delle stelle di neutroni"),
  ("Perché materia oscura e materia ordinaria sono quasi nella stessa quantità?", "Coincidenza cosmica"),
  ("Esiste una sola teoria che spieghi tutte le forze?", "Teoria del tutto"),
  ("Come nascono i campi magnetici delle galassie?", "Magnetismo cosmico"),
  ("Come fa la polvere a diventare un pianeta?", "Formazione dei pianeti"),
  ("Da dove veniva il segnale «Wow!» del 1977?", "Segnale Wow!, 1977"),
  ("Se l'universo è così grande, perché non abbiamo ancora incontrato nessuno?", "Paradosso di Fermi"),
  ("Da dove viene lo spin del protone?", "Crisi dello spin del protone"),
  ("Perché le particelle hanno proprio queste masse?", "Masse dei fermioni"),
  ("L'acqua calda gela davvero prima di quella fredda?", "Effetto Mpemba"),
  ("Perché il ghiaccio è scivoloso?", "Scivolosità del ghiaccio"),
  ("Esiste un nono pianeta oltre Nettuno?", "Pianeta Nove"),
  ("Perché lo spazio ha tre dimensioni e il tempo una sola?", "Dimensioni dello spazio-tempo"),
  ("Il bosone di Higgs è una particella elementare o composta?", "Natura del bosone di Higgs"),
  ("Esiste la supersimmetria?", "Supersimmetria"),
  ("La teoria delle stringhe descrive il nostro mondo?", "Teoria delle stringhe"),
  ("La gravità segue la legge di Newton anche sotto il millimetro?", "Gravità a corta distanza"),
  ("Esiste un fondo di onde gravitazionali dai primi istanti dell'universo?", "Onde gravitazionali primordiali"),
  ("Perché il campo magnetico della Terra si inverte, e quando lo rifarà?", "Inversioni del campo geomagnetico"),
  ("Che cosa fa durare per secoli la Grande Macchia Rossa di Giove?", "Grande Macchia Rossa"),
  ("Perché il ciclo del Sole dura undici anni?", "Ciclo solare"),
  ("Si può costruire un computer quantistico grande e senza errori?", "Correzione degli errori quantistici"),
  ("La meccanica quantistica è completa?", "Completezza della meccanica quantistica, 1935"),
]

def one():
    if random.random() < .52:
        q, src = random.choice(MATEMATICA); return 'matematica', q, src
    q, src = random.choice(FISICA); return 'fisica', q, src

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
idx['items'] = [it for it in idx['items'] if it.get('voice') == 'bambino o bambina' and it.get('v') == 10 and it.get('kind') in ('matematica', 'fisica')]   # solo la voce attuale e solo le domande aperte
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
    idx['items'].insert(0, {'f': f'q/{h}.mp3', 'q': q, 'kind': k, 'src': src, 'engine': eng, 'voice': 'bambino o bambina', 'v': 10, 'd': f'q/{h}_d.mp3', 'dur': dur, 'made': stamp})
    print(f'{k:9s} {dur:5.2f}s  {q}')
idx['items'] = idx['items'][:KEEP]
idx['asked'] = idx['asked'][-100:]   # dopo molte altre, una domanda può tornare: l'uguale, diverso
keep = {os.path.basename(it['f']) for it in idx['items']} | {os.path.basename(it['d']) for it in idx['items'] if it.get('d')}
for fn in os.listdir(OUT):
    if fn.endswith('.mp3') and fn not in keep: os.remove(f'{OUT}/{fn}')
idx['updated'] = stamp
json.dump(idx, open(f'{OUT}/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
