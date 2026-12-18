# CoAP Client & Server (Tkinter + aiocoap)

Progetto in Python con interfaccia grafica **Tkinter** e libreria asincrona **aiocoap** per testare richieste **CoAP** in locale (`coap://127.0.0.1:5683`), includendo un server di esempio, la resource discovery e una seconda finestra per l'invio manuale di richieste.

## Struttura del repository

- `Server_Coap.py` — Server CoAP locale in ascolto su `127.0.0.1:5683` con gestione di base per `GET`, `POST`, `PUT` e `DELETE` (resta attivo per 100 secondi salvo interruzione manuale).
- `First_Window.py` — Finestra principale del client: tabella con URL predefinito, pulsante per la resource discovery (`/.well-known/core`), salvataggio dei risultati in `discovery_data.json` e avvio della seconda finestra.
- `Second_Window.py` — Finestra secondaria per selezionare una risorsa da `discovery_data.json`, scegliere metodo (`GET`, `POST`, `PUT`, `DELETE`) e `Content-Type`, inserire un payload e visualizzare la risposta.

## Requisiti

- Python 3.10+ (il codice usa `match`/`case` in `Second_Window.py`)
- `tkinter` (generalmente incluso nella distribuzione standard di Python)
- `aiocoap`

Installazione della dipendenza:

```bash
pip install aiocoap
