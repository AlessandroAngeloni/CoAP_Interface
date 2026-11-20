import asyncio
import aiocoap
from aiocoap import *
from aiocoap.resource import Resource


class CoAPResource(Resource):
    async def render_get(self, request):
        # Logica per gestire le richieste GET
        payload = b"Hello, CoAP from server with GET request!"

        # Aggiungi opzioni alla risposta
        response = Message(payload=payload)
        response.opt.content_format = 0  # Testo normale (text/plain)
        # response.opt.resource_type = "sensor"  # Tipo della risorsa
        return response

    async def render_post(self, request):
        # Logica per gestire le richieste POST
        payload = b"Hello, CoAP from server with POST request!"
        return Message(payload=payload)

    async def render_put(self, request):
        # Logica per gestire le richieste PUT
        payload = b"Hello, CoAP from server with PUT request!"

        # Aggiungi opzioni alla risposta
        response = Message(payload=payload)
        response.opt.content_format = 0  # Testo normale (text/plain)
        # response.opt.resource_type = "sensor"  # Tipo della risorsa
        return response

    async def render_delete(self, request):
        # Logica per gestire le richieste DELETE
        return Message(code=aiocoap.DELETED)


async def main():
    # Creazione del contesto del server CoAP con l'indirizzo IP specificato
    protocol = await Context.create_server_context(
        CoAPResource(),
        bind=('127.0.0.1', 5683)
    )

    print("Server CoAP in ascolto su coap://127.0.0.1")

    try:
        # Attendi il completamento
        await asyncio.sleep(100)
    except KeyboardInterrupt:
        print("Server CoAP interrotto")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Server CoAP interrotto")
        exit()