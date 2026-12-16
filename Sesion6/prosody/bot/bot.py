# coding: utf-8
import getpass   # pedir la contraseña sin que se vea en pantalla
import logging   # para ver lo que hace slixmpp
import ssl       # para configurar el cifrado TLS
from slixmpp import ClientXMPP   # clase base de un cliente XMPP
import os


class MiBot(ClientXMPP):

    def __init__(self, jid, clave):
        super().__init__(jid, clave)   # constructor de la clase base

        # Eventos de siempre
        self.add_event_handler("session_start", self.callback_para_session_start)
        self.add_event_handler("message", self.callback_para_message)

        # Eventos nuevos: los genera el plugin xep_0085 (chatstates) cuando llega
        # una stanza <active/>, <composing/>, <paused/> o <inactive/>
        self.add_event_handler("chatstate_active", self.callback_activo)
        self.add_event_handler("chatstate_composing", self.callback_escribiendo)
        self.add_event_handler("chatstate_paused", self.callback_pausa)
        self.add_event_handler("chatstate_inactive", self.callback_inactivo)
        self.ocupados = set()                                   # apunta quién está en "No molestar"
        self.add_event_handler("presence_dnd", self.al_ocuparse)        # dnd = "No molestar"
        self.add_event_handler("presence_available", self.al_volver)    # available = "Disponible"

    async def callback_para_session_start(self, evento):
        self.send_presence()      # avisa de que el bot está online
        await self.get_roster()   # pide el roster (algunos servidores lo exigen)

    async def callback_para_message(self, evento):
        # Solo respondemos a mensajes de tipo "chat"
        if evento["type"] == "chat":
            texto = evento["body"]                  # lo que nos ha escrito el usuario
            print(f"Recibido un mensaje de tipo {evento['type']} desde {evento['from']}")
            print(f"Que dice: {texto}")

            msg = self.Message()                    # mensaje vacío para la respuesta
            msg["to"] = evento["from"]              # a quien nos escribió
            msg["type"] = "chat"
            msg["chat_state"] = "active"            # para que Pidgin siga mandando chatstates

            if texto.startswith("=") and "%" in texto:       # "=12%4": toca mirar si es múltiplo
                try:
                    a, b = texto[1:].split("%")              # quita el "=" y parte en "12" y "4"
                    n1 = int(a)                              # primer número (entero)
                    n2 = int(b)                              # segundo número (entero)
                    if n2 == 0:                              # no se puede dividir entre cero
                        msg["body"] = "No se puede dividir entre 0"
                    elif n1 % n2 == 0:                       # resto 0 significa que es múltiplo
                        msg["body"] = f"{n1} es múltiplo de {n2}"
                    else:                                    # si sobra algo, no lo es
                        msg["body"] = f"{n1} no es múltiplo de {n2}"
                except ValueError:                           # si no llegan dos enteros
                    msg["body"] = "Escríbelo así: =12%4"
            elif texto.startswith("="):                      # calculadora para el resto de "=..."
                expresion = texto[1:]               # quitamos el "=" y nos quedamos con "2**10"
                try:
                    # eval ejecuta la cadena como una expresión de Python.
                    # Le pasamos globals sin builtins y sin variables, para que el usuario
                    # no pueda llamar a funciones peligrosas ni leer variables del programa.
                    resultado = eval(expresion, {"__builtins__": {}}, {})
                    msg["body"] = str(resultado)    # el resultado, convertido a texto
                except Exception as error:
                    # Si la expresión está mal escrita (por ejemplo "=2+"), no se cae el bot
                    msg["body"] = f"Error: {error}"
            else:
                msg["body"] = f"¿{texto}?"          # si no empieza por "=", sigue haciendo de eco

            msg.send()                              # lo envía (sin await)

    # evento["from"].bare es el JID sin recurso (manolo@ingserv016, no manolo@ingserv016/casa)
    async def callback_activo(self, evento):
        print(f"{evento['from'].bare} está activo")

    async def callback_escribiendo(self, evento):
        print(f"{evento['from'].bare} está escribiendo...")

    async def callback_pausa(self, evento):
        print(f"{evento['from'].bare} ha parado de escribir")

    async def callback_inactivo(self, evento):
        print(f"{evento['from'].bare} está inactivo")

    async def al_ocuparse(self, presencia):
        quien = presencia["from"].bare                  # usuario sin el recurso
        if quien == "test@ingserv016":                  # solo vigilamos a test
            self.ocupados.add(quien)                    # recordamos que está ocupado
            self.send_message(mto=quien, mbody="De acuerdo, no te molesto", mtype="chat")

    async def al_volver(self, presencia):
        quien = presencia["from"].bare
        if quien in self.ocupados:                      # solo si antes estaba ocupado
            self.ocupados.remove(quien)                 # lo borramos de la lista
            self.send_message(mto=quien, mbody="Ya puedo escribirte", mtype="chat")

# --- Programa principal ---
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(levelname)-8s %(message)s')

    jid = "bot@ingserv016"
    # Contraseña: si existe la variable BOT_CLAVE la usa; si no, la pide por teclado
    clave = os.environ.get("BOT_CLAVE") or getpass.getpass("Contraseña del bot: ")
    # Servidor: si existe XMPP_HOST lo usa (en Docker será "prosody"); si no, "localhost"
    ip = os.environ.get("XMPP_HOST", "localhost")
    puerto = 5222

    cliente = MiBot(jid, clave)
    cliente.register_plugin("xep_0085")   # activa la extensión chatstates (XEP-0085)

    # Certificado autofirmado: para pruebas desactivamos la verificación
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    cliente.ssl_context = ssl_context

    cliente.connect((ip, puerto))
    cliente.process(forever=True)