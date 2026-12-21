from dataclasses import dataclass

LENTA_MS = 200


@dataclass(frozen=True)
class Esito:
    ok: bool | None  # None: prova non eseguita
    ms: float | None = None
    dettaglio: str = ""
    codice: int | None = None  # solo per la prova web


@dataclass(frozen=True)
class Diagnosi:
    causa: str
    punto: str  # tratto della rete da evidenziare
    titolo: str
    azione: str
    certezza: str


DIAGNOSI = {d.causa: d for d in (
    Diagnosi("nessuna", "", "La rete funziona",
             "Non devi fare nulla.", "alta"),
    Diagnosi("lenta", "internet", "Latenza elevata rilevata",
             "È una sola misura: ripeti la prova. Se resta alta, ferma i "
             "download e riprova vicino al router.", "bassa"),
    Diagnosi("portale", "web", "Questa rete chiede un accesso",
             "Apri il browser e completa la pagina di login della rete.", "media"),
    Diagnosi("scollegato", "rotta", "Il computer non è collegato a una rete",
             "Controlla il cavo o ricollegati al Wi-Fi.", "alta"),
    Diagnosi("gateway", "gateway", "Il router non risponde",
             "Avvicinati al router. Se non basta, riavvialo.", "media"),
    Diagnosi("provider", "internet", "Il guasto è oltre il tuo computer",
             "Controlla le spie del router, poi contatta il provider.", "media"),
    Diagnosi("dns", "dns", "I nomi dei siti non vengono tradotti",
             "Prova un altro server DNS, per esempio 9.9.9.9.", "alta"),
    Diagnosi("web", "web", "Internet risponde, ma il web no",
             "Controlla firewall, proxy e VPN.", "media"),
    Diagnosi("incerta", "dns", "Il web non risponde, causa non chiara",
             "Non è stato possibile provare il DNS: controlla che il comando "
             "getent sia installato.", "bassa"),
)}


def trova_causa(prove: dict[str, Esito]) -> Diagnosi:
    return DIAGNOSI[_causa(prove)]


def _causa(p):
    web = p["web"]
    if web.ok:  # se il web va, le prove precedenti non sono guasti
        return "lenta" if (p["internet"].ms or 0) > LENTA_MS else "nessuna"
    if web.codice and (web.codice in (200, 511) or 300 <= web.codice < 400):
        return "portale"
    if not p["rotta"].ok:
        return "scollegato"
    if p["internet"].ok:
        return {True: "web", False: "dns", None: "incerta"}[p["dns"].ok]
    return "gateway" if p["gateway"].ok is False else "provider"
