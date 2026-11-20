from tkinter import *
import asyncio
import aiocoap
from aiocoap import *
import json  # Per salvare i dati della discovery in un file
import subprocess

global discovery_data
discovery_data = {}  # Dizionario per memorizzare i dettagli della discovery


async def coap_get_request(url):
    # Crea un contesto CoAP
    protocol = await Context.create_client_context()

    # Costruisci la richiesta GET CoAP
    request = Message(code=aiocoap.GET, uri=url)

    # Invia la richiesta
    try:
        response = await protocol.request(request).response

        # Estrai le opzioni dalla risposta
        options = {
            "Content-Format": response.opt.content_format,
            "IF-Match": response.opt.if_match,
            "Max-Age": response.opt.max_age,
            "ETag": response.opt.etag
        }
        return response.payload.decode("utf-8"), options

    except Exception as e:
        return f"Failed to fetch resource: {e}", {}


async def resource_discovery(url):
    discovery_url = url + "/.well-known/core"  # Path per la resource discovery
    print(f"Initiating resource discovery at: {discovery_url}")

    # Effettua una richiesta al percorso /.well-known/core
    result, _ = await coap_get_request(discovery_url)
    return result


async def get_resource_details(url):
    # Effettua una richiesta GET CoAP per ottenere i dettagli della risorsa
    result, options = await coap_get_request(url)
    return result, options


def But_Open(o):
    # Recupera l'URL dalla riga selezionata
    url_entry = rows[o][3]  # Supponendo che la colonna 3 contenga l'URL
    url = url_entry.get()

    if url:
        print(f"Sending CoAP request to {url}")

        # Avvia la richiesta CoAP asincrona
        result, options = asyncio.run(coap_get_request(url))
        print(f"CoAP Response for row {o}: {result}")

        # Aggiorna le celle della riga con le opzioni
        rows[o][1].delete(0, END)
        rows[o][1].insert(END, options.get("IF-Match", "N/A"))

        rows[o][2].delete(0, END)
        rows[o][2].insert(END, options.get("Content-Format", "N/A"))

    else:
        print("URL is empty or invalid.")


def But_Discovery():
    for i in range(1,nRows):
        # Recupera l'URL della prima riga
        url_entry = rows[i][3]  # Supponendo che la colonna 3 contenga l'URL
        url = url_entry.get()

        # Imposta "N/A" come valore predefinito per le colonne IF e CT
        rows[i][1].delete(0, END)
        rows[i][1].insert(END, "N/A")

        rows[i][2].delete(0, END)
        rows[i][2].insert(END, "N/A")

        if url:
            print(f"Performing resource discovery on {url}")

            # Avvia la discovery CoAP asincrona
            result = asyncio.run(resource_discovery(url))
            print(f"Resource Discovery Response: {result}")

            # Aggiorna la tabella con le risorse scoperte
            if result:
                # Suddividi le risorse trovate (usando la virgola come separatore)
                resources = result.split(",")  # Simula una divisione delle risorse

                for idx, resource in enumerate(resources, start=1):  # Partiamo dalla riga 1
                    if idx < nRows:
                        # Costruisci l'URL completo per la risorsa
                        resource_url = url + resource.strip()

                        # Ottieni i dettagli della risorsa
                        try:
                            _, options = asyncio.run(get_resource_details(resource_url))

                            # Salva i dati della discovery nel dizionario
                            discovery_data[resource_url] = options
                            print(f"{resource_url}: {discovery_data[resource_url]}")

                            # Inserisci i valori reali nelle colonne IF e CT
                            rows[idx][1].delete(0, END)
                            rows[idx][1].insert(END, options.get("IF-Match", "N/A"))

                            rows[idx][2].delete(0, END)
                            rows[idx][2].insert(END, options.get("Content-Format", "N/A"))


                        except Exception as e:
                            print(f"Failed to get details for {resource_url}: {e}")
                            rows[idx][1].delete(0, END)
                            rows[idx][1].insert(END, "Error")

                            rows[idx][2].delete(0, END)
                            rows[idx][2].insert(END, "Error")

            # Salva i parametri della discovery in un file JSON
            with open("discovery_data.json", "w") as json_file:
                json.dump(discovery_data, json_file, indent=4)
                print("Discovery data saved to discovery_data.json")
                print(discovery_data)
        else:
            print("URL is empty or invalid.")


def Table():
    global rows
    headers = ['ID', 'IF', 'CT', 'URL']
    rows = []
    for r in range(nRows):
        cols = []
        for c in range(nCols):
            e = Entry(p2, width=20, font=('Arial', 10))
            e.grid(row=r, column=c)

            if (r == 0):
                e.insert(END, headers[c])
            else:
                if c == 3:  # Colonna URL
                    e.insert(END, f"coap://127.0.0.1:5683")
            cols.append(e)

        # Aggiungi il pulsante "Open" per ogni riga (eccetto la prima con gli header)
        if r > 0:
            Button_Table(p2, r)
        rows.append(cols)


def Button_Table(p2, r):
    b = Button(p2, text="Save", bg="lightgrey", command=lambda: But_Open(r), width=5)
    b.grid(row=r, column=nCols)

def run_second_window():
    """
    Questa funzione esegue il file Second_Window.py.
    """
    try:
        subprocess.Popen(["python", "Second_Window.py"])
        print("Second_Window.py avviato con successo.")
    except Exception as e:
        print(f"Errore nell'avvio di Second_Window.py: {e}")


if __name__ == '__main__':
    try:
        rows = []
        root = Tk()
        root.title("CoAP Client")
        root.geometry("800x500")
        root.maxsize(2000, 2000)
        root.config(bg="lightgrey")

        p2 = PanedWindow()
        p2.grid(row=7, column=0)

        nRows = 2
        nCols = 4

        t = Table()

        # Aggiungi un pulsante per la resource discovery
        discovery_btn = Button(p2, text="Discover Resources", command=But_Discovery, width=15)
        discovery_btn.grid(row=12, column=0, padx=5, pady=5)

        # Aggiungi il nuovo pulsante per aprire Second_Window.py
        open_second_window_btn = Button(p2, text="Open Client Window", command=run_second_window, width=15)
        open_second_window_btn.grid(row=12, column=1, padx=5, pady=5)

        root.mainloop()
    except KeyboardInterrupt:
        pass