from tkinter import *
from tkinter import ttk
import asyncio
import aiocoap
from aiocoap import *
import json

def load_discovery_data():
    global discovery_data
    try:
        with open('discovery_data.json', 'r') as f:
            discovery_data = json.load(f)
            print("Discovery data loaded successfully.")
    except FileNotFoundError:
        print("File discovery_data.json not found.")
        discovery_data = {}
    except json.JSONDecodeError:
        print("Error decoding JSON from discovery_data.json.")
        discovery_data = {}

def update_resource_display(event):
    # Mostra il valore della risorsa selezionata
    selected_resource = resource_combobox.get()
    selected_resource_value = discovery_data.get(selected_resource, "Resource data not available")
    req[2]=selected_resource

def Coap_Request(n):
    code=None
    match n:
        case 11:
            code=aiocoap.GET
            print("GET Request")
            Type_of_req.config(state='normal')
            Type_of_req.delete(0, 'end')
            Type_of_req.insert(0, "GET")
            Type_of_req.config(state='readonly')
        case 12:
            code=aiocoap.POST
            print("POST Request")
            Type_of_req.config(state='normal')
            Type_of_req.delete(0, 'end')
            Type_of_req.insert(0, "POST")
            Type_of_req.config(state='readonly')
        case 13:
            code=aiocoap.PUT
            print("PUT Request")
            Type_of_req.config(state='normal')
            Type_of_req.delete(0, 'end')
            Type_of_req.insert(0, "PUT")
            Type_of_req.config(state='readonly')
        case 14:
            code=aiocoap.DELETE
            print("DELETE Request")
            Type_of_req.config(state='normal')
            Type_of_req.delete(0, 'end')
            Type_of_req.insert(0, "DELETE")
            Type_of_req.config(state='readonly')

    global req
    req[0]=code


def Content_Type(m):
    global content_type
    if m == 0:
        content_type = 'text/plain'
    elif m == 40:
        content_type = 'application/link-format'
    elif m == 41:
        content_type = 'application/xml'
    elif m == 42:
        content_type = 'application/octet-stream'
    elif m == 47:
        content_type = 'application/exi'
    elif m == 50:
        content_type = 'application/json'

    if content_type:
        print(content_type)
        Type_of_CT.config(state='normal')
        Type_of_CT.delete(0, 'end')
        Type_of_CT.insert(0, content_type)
        Type_of_CT.config(state='readonly')

    if content_type is None:
        print("Unsupported content type")
        return

    req[1] = m



async def Coap_Protocol(req):
    protocol = await Context.create_client_context()
    # print(req)

    uri = "coap://127.0.0.1:5683"

    # Se il tipo di richiesta è PUT, usa il contenuto del riquadro "Request" come payload
    payload = None
    if req[0] == aiocoap.PUT:
        payload_text = req_payload.get("1.0", "end-1c")  # Ottieni il testo dal riquadro "Request"
        payload = payload_text.encode("utf-8")  # Converte il testo in bytes
        req[3]=payload_text
    else:
        payload = b'Test data'  # Default payload per altri tipi di richiesta
        req[3]=None

    request = Message(code=req[0], uri=uri, payload=b'Test data')
    request.opt.content_format = req[1]

    try:
        response = await protocol.request(request).response
        print(f'Result: {response.code}\nPayload: {response.payload.decode("utf-8")}')

        # Aggiorna il riquadro "Response"
        resp_payload.delete("1.0", "end")  # Cancella il contenuto precedente
        resp_payload.insert("1.0",f"Code: {response.code}\nPayload: {response.payload.decode('utf-8')}")  # Mostra il nuovo contenuto

    except Exception as e:
        print('Failed to fetch resource:')
        print(e)


if __name__ == '__main__':
    # Carica i dati di discovery
    load_discovery_data()

    req = [None, None, None, None]
    root = Tk()
    root.title("Second Window")
    root.geometry("900x500")
    root.maxsize(1500, 1500)
    root.config(bg="lightgrey")

    enter_info = Label(root, text="Information about resource: ", bg="lightgrey")
    enter_info.grid(row=0, column=1, columnspan=4, padx=5, pady=5)

    Label(root, text="Resource", bg="lightgrey").grid(row=1, column=1, padx=5, pady=5, sticky=E)


    # Creazione del combobox per selezionare le risorse
    resource_options = list(discovery_data.keys())
    resource_combobox = ttk.Combobox(root, values=resource_options, state="readonly", width=50)
    resource_combobox.grid(row=1, column=2, padx=5, pady=5)
    resource_combobox.bind("<<ComboboxSelected>>", update_resource_display)

    if resource_options:
        resource_combobox.current(0)  # Imposta il primo elemento come selezionato


    request = Menubutton(root, text="Request Type")
    request.grid(row=2, column=2, padx=5, pady=5, sticky=W)
    request.menu = Menu(request, tearoff=0)
    request["menu"] = request.menu

    Type_of_req = Entry(root, bd=3)
    Type_of_req.grid(row=3, column=2, padx=5, pady=5)

    request.menu.add_cascade(label="Get", command=lambda: Coap_Request(11))
    request.menu.add_cascade(label="Post", command=lambda: Coap_Request(12))
    request.menu.add_cascade(label="Put", command=lambda: Coap_Request(13))
    request.menu.add_cascade(label="Delete", command=lambda: Coap_Request(14))

    content_type = Menubutton(root, text="Content Type")
    content_type.grid(row=4, column=2, padx=5, pady=5, sticky=W)
    content_type.menu = Menu(content_type, tearoff=0)
    content_type["menu"] = content_type.menu

    Type_of_CT = Entry(root, bd=3, width=23)
    Type_of_CT.grid(row=5, column=2, padx=5, pady=5)

    content_type.menu.add_cascade(label="Text-Plain", command=lambda: Content_Type(0))
    content_type.menu.add_cascade(label="Link-Format", command=lambda: Content_Type(40))
    content_type.menu.add_cascade(label="XML", command=lambda: Content_Type(41))
    content_type.menu.add_cascade(label="Octet-Stream", command=lambda: Content_Type(42))
    content_type.menu.add_cascade(label="EXI", command=lambda: Content_Type(47))
    content_type.menu.add_cascade(label="JSON", command=lambda: Content_Type(50))
    content_type.grid()


    p1 = PanedWindow(root)
    p1.grid(row=6, column=2)

    req_payload = Text(
        p1,
        height=5,
        width=45
    )
    req_payload.grid(row=6, column=2)

    send = Button(root, text="SEND", command=lambda: asyncio.run(Coap_Protocol(req)))
    send.grid(row=7, column=2, padx=5, pady=5)

    p2 = PanedWindow(root)
    p2.grid(row=8, column=2)

    resp_payload = Text(
        p2,
        height=5,
        width=55
    )
    resp_payload.grid(row=8, column=2)

    root.mainloop()

    print(req)