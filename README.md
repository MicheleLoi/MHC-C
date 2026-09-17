# MHC-C — metodo e cattura per gli assistenti AI

Una sola versione ufficiale per Claude Cowork, Claude Code e Codex.
Autore: Michele Loi. Licenza: AGPL-3.0-only.

Otto skill: `mhc-status`, `mhc-onboard`, `mhc-note`, `mhc-trace`, `mhc-modlog`,
`mhc-pdl`, `mhc-output`, `mhc-place`. Aiutano a conservare fonti, ragioni,
alternative, revisioni e questioni aperte in file locali, con gli schemi del progetto.

## Con o senza Giano

MHC-C funziona autonomamente. Quando il progetto è tracciato da Giano, riconosce
il contesto e usa il ponte separato fornito da Giano. Non distribuisce quel ponte.
Giano non distribuisce MHC-C e non deve conoscerlo.

MHC-C conserva il lavoro metodologico: ricostruzione dalle fonti prima della
vecchia sintesi, confronto con la memoria umana, tensioni e catture mancanti.
Il ponte gestisce presenza, proposte ed esiti; Giano gestisce sedute, registro,
Git, trascrizione e notaio. Ratifica nell'app e revisione del contenuto sono distinte.
Il contesto letto dal disco non dimostra un processo vivo o una ricevuta remota.

## Installazione e distribuzione

Vedi [SETUP.md](SETUP.md). La cartella `mhc-c/` contiene gli ingressi delle
piattaforme e un solo corpo di skill e helper. Il caricamento Claude mantiene
`.claude-plugin/plugin.json`, `skills/` e gli stessi nomi; Codex aggiunge il proprio
manifest separato. Per Cowork è disponibile anche l'ingresso `SKILL.md` alla radice.

`python tools/build_packages.py` produce l'unico archivio `dist/mhc-c.zip` e
la sua impronta. Non esistono edizioni Giano, Codex o Cowork con codice distinto.
La storia delle versioni precedenti rimane in Git.

## Verifica

`python -m unittest discover -s tests -v` verifica contesto, routing, schemi,
cattura, protezione della storia e pacchetto riproducibile.
`claude plugin validate mhc-c --strict` verifica il formato Claude.

Python 3.10+; PyYAML 6.0.3 è incluso con licenza MIT. Nessun pip, client MHC-H o
notaio MCP richiesto. Le funzioni H di ancestry-check, riancoraggio e tabellone
tra macchine non sono implementate qui. Caricamento vivo in Cowork, gesti umani
e ricevute remote richiedono prove distinte dalle fixture automatiche.
