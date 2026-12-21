"""Prove reali, solo per Linux. Contattano 1.1.1.1, 9.9.9.9 e gstatic.com."""
import re
import socket
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from time import perf_counter
from netpulse.diagnosi import Esito

SITO = "connectivitycheck.gstatic.com"


def _ms(inizio):
    return round((perf_counter() - inizio) * 1000, 1)


def rotta_predefinita(tabella: str):
    """Restituisce (interfaccia, gateway o None), oppure None."""
    rotte = []
    for riga in tabella.splitlines()[1:]:
        c = riga.split()
        if len(c) < 8 or c[1] != "00000000" or c[7] != "00000000":
            continue
        flag = int(c[3], 16)
        if not flag & 1 or flag & 0x200:  # spenta o rifiutata
            continue
        ip = None
        if flag & 2:
            ip = socket.inet_ntoa(struct.pack("<L", int(c[2], 16)))
        rotte.append((int(c[6]), c[0], ip))
    return min(rotte, key=lambda r: r[0])[1:] if rotte else None


def prova_gateway(ip):
    if not ip:
        return Esito(None, dettaglio="Nessun router da provare")
    try:
        r = subprocess.run(["ping", "-n", "-c", "1", "-W", "1", ip],
                           capture_output=True, text=True, timeout=3)
    except FileNotFoundError:
        return Esito(None, dettaglio="Comando ping non installato")
    except subprocess.TimeoutExpired:
        return Esito(False, dettaglio=ip)
    tempo = re.search(r"=([\d.]+) ms", r.stdout)
    return Esito(r.returncode == 0, float(tempo[1]) if tempo else None, ip)


def prova_internet():
    for ip in ("1.1.1.1", "9.9.9.9"):
        inizio = perf_counter()
        try:
            with socket.create_connection((ip, 443), timeout=2):
                return Esito(True, _ms(inizio), ip)
        except OSError:
            continue
    return Esito(False, dettaglio="1.1.1.1 e 9.9.9.9 non rispondono")


def prova_dns():
    inizio = perf_counter()
    try:  # getent si può interrompere, getaddrinfo no
        r = subprocess.run(["getent", "ahosts", SITO],
                           capture_output=True, timeout=4)
    except FileNotFoundError:
        return Esito(None, dettaglio="Comando getent non installato")
    except subprocess.TimeoutExpired:
        return Esito(False, dettaglio="Tempo scaduto")
    return Esito(r.returncode == 0, _ms(inizio), SITO)


def prova_web():
    """Il sito risponde sempre 204: altro indica un portale di accesso."""
    inizio = perf_counter()
    connessione = HTTPConnection(SITO, timeout=3)
    try:
        connessione.request("GET", "/generate_204")
        codice = connessione.getresponse().status
    except (OSError, HTTPException):
        return Esito(False, dettaglio="Nessuna risposta")
    finally:
        connessione.close()
    return Esito(codice == 204, _ms(inizio), f"HTTP {codice}", codice)


def esegui() -> dict[str, Esito]:
    rotta = rotta_predefinita(Path("/proc/net/route").read_text())
    interfaccia, ip = rotta or ("", None)
    with ThreadPoolExecutor(3) as pool:
        gateway = pool.submit(prova_gateway, ip)
        internet = pool.submit(prova_internet)
        dns = pool.submit(prova_dns)
    nomi = dns.result()
    return {
        "rotta": Esito(rotta is not None,
                       dettaglio=interfaccia or "Nessuna rotta predefinita"),
        "gateway": gateway.result(),
        "internet": internet.result(),
        "dns": nomi,
        "web": (Esito(None, dettaglio="Saltata: il DNS non risponde")
                if nomi.ok is False else prova_web()),
    }
