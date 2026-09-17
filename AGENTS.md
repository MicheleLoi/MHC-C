# MHC-C: una sola versione ufficiale

La sorgente autorevole è questo repository, pubblicato come MicheleLoi/MHC-C.
Mantieni un solo corpo di skill e helper per Cowork, Claude Code e Codex.
I manifest e gli ingressi di piattaforma possono differire; la logica non va
copiata in edizioni per piattaforma o in una variante separata per Giano.
`tools/build_packages.py` genera un unico `dist/mhc-c.zip` dalla sorgente corrente.
Conserva le versioni precedenti in Git, non in cartelle o archivi paralleli.

Giano distribuisce solo il suo ponte. MHC-C lo utilizza quando il progetto è
tracciato, senza incorporarlo, installarlo o ricrearne il ciclo. Il percorso
senza Giano rimane disponibile. Preserva i dati e gli schemi dei progetti.

Proteggi il caricamento Claude: conserva `.claude-plugin/plugin.json`, la
cartella `skills/` e i nomi delle otto skill. I metadati Codex stanno nel proprio
manifest. Verifica con `claude plugin validate mhc-c --strict`, l'inventario
`claude --plugin-dir ./mhc-c plugin details mhc-c`, i validatori Codex e la suite
Python. Il caricamento vivo in Cowork richiede una prova separata; non dedurlo
soltanto dalla struttura dello zip o dalla validazione Claude Code.
