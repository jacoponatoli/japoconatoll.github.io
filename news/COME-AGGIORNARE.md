# News: come si aggiornano

La pagina `news/` mostra le news dell'ultimo mese in una sola schermata, senza scroll, a riquadri incastrati.
I mesi passati restano in archivio (link in alto a destra: anno e mesi).

## File
- `mesi/elenco.js`: l'elenco dei mesi, dal più vecchio al più recente: `window.NEWS_ELENCO = ["2026-12", "2027-01"];`
- `mesi/AAAA-MM.js`: un file per mese, sullo stesso modello di `mesi/2026-12.js`.

## Ogni fine mese
1. Creare `mesi/AAAA-MM.js` per il mese che finisce, copiando la forma di `2026-12.js`.
2. Aggiungere `"AAAA-MM"` in fondo a `mesi/elenco.js`. I file dei mesi vecchi non si toccano mai.
3. Contenuto: solo cose di quel mese, 8–12 voci. Fonti: lavori nuovi o cambiati sul sito (git log del mese,
   lista Onlife in `index.html`), articoli del blog (`blog/posts.js`), CV (`cv/cv.js`), quello che si trova
   in rete su "Jacopo Natoli" (mostre, articoli, interviste), la memoria su Jacopo. Una citazione breve dalla
   sua tesi di dottorato (Google Doc "Tesi di dottorato") e un pensiero breve dai suoi testi del mese, se ci sono.
   Niente cose private (domande in corso, soldi, scuola, famiglia, salute): solo ciò che è già pubblico o sul sito.
4. Voci: `{ a: "nome-area", d: "data", t: "titolo", x: "una riga", u: "link" }`; `q: 1` per citazioni; `img: "img/AAAA-MM-nome.webp"` per mettere un'immagine (screenshot del lavoro, foto, fotogramma) nelle news che ne hanno una: file WEBP in `news/img/`, circa 900 px, qualità 72. Le immagini di altri autori solo se libere (pubblico dominio o licenza aperta).
   Testi in italiano, brevi, nel modo di scrivere di Jacopo: precisi, senza enfasi, niente frasi da IA.
5. Griglia: `griglia` (6 colonne, 4 righe) e `griglia_telefono` (2 colonne, una riga per voce o due voci).
   Ogni nome d'area deve formare un rettangolo. Le voci più importanti prendono i riquadri più grandi.
6. Controllare con un browser (1280×800 e 390×780) che la pagina non scorra e che nessun riquadro trabocchi,
   poi commit e push su `main`.
