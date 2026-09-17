# Installare MHC-C

Una sola sorgente ufficiale: https://github.com/MicheleLoi/MHC-C
Un solo pacchetto: `mhc-c.zip`, generato da questo repository. La versione
è nei manifest; i file delle skill sono gli stessi su tutte le piattaforme.

## Claude Cowork

Carica `mhc-c.zip` con la funzione di caricamento delle skill nelle impostazioni
Claude. Il file `mhc-c/SKILL.md` è l'ingresso Cowork e richiama le otto skill
comuni. Se usi il caricamento dei plugin, lo stesso archivio conserva il manifest
`.claude-plugin/plugin.json` e la cartella `skills/` del plugin Claude.
Apri una conversazione con accesso alla cartella del progetto e usa MHC-C.
Il caricamento effettivo su Cowork va verificato nell'interfaccia.

## Claude Code

Il marketplace ufficiale e il nome del plugin restano invariati: `MHC-C`, `mhc-c`.
Aggiorna il plugin da quel marketplace. Per provarlo direttamente dalla sorgente:
`claude --plugin-dir "PERCORSO_REPOSITORY/mhc-c"`
Invoca `/mhc-c:mhc-status`. Non caricare due copie dello stesso plugin nella sessione.

## Codex

Estrai lo stesso zip o usa la cartella `mhc-c/` del repository ufficiale.
Chiedi a plugin-creator di registrarla e installarla come plugin personale
`mhc-c`, conservando gli altri plugin e le impostazioni dei progetti.
Avvia una nuova task locale nel progetto e invoca `$mhc-status`.
Il manifest Codex è separato da quello Claude; usa le stesse otto skill.

## Collegamento opzionale con Giano

Giano distribuisce solo il proprio ponte. Preparalo nell'app per la piattaforma
scelta e caricalo: `mhc-giano` in Cowork, `giano-tracing` in Codex/Claude Code.
MHC-C è installato separatamente e non contiene né installa quel ponte.
Apri la stessa cartella come Fascicolo tracciato in Giano. MHC-C riconosce il
marker prodotto da Giano; il ponte stabilisce presenza e SID. MHC-C legge quel
contesto e affida le proposte al ponte già caricato, senza un secondo avvio.
Un `tracing_backend` esplicito incompatibile richiede di risolvere il conflitto;
le skill disabilitate nel progetto restano disabilitate.
Senza Giano rimane disponibile il percorso autonomo. Una vecchia cartella
`registro/` da sola non attiva Giano. Schemi e archivi esistenti sono conservati.

Python 3.10+ per gli helper; PyYAML è incluso, nessun pip o client legacy necessario.
La trascrizione va attivata in Giano. Proposte, revisione editoriale e ricevute
remote sono risultati distinti: l'utente decide gli atti e la chiusura nell'app.
