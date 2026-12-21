from netpulse.diagnosi import Esito

SANA = {
    "rotta": Esito(True, dettaglio="wlan0"),
    "gateway": Esito(True, 3.1, "192.0.2.1"),
    "internet": Esito(True, 18.4, "1.1.1.1"),
    "dns": Esito(True, 12.7, "connectivitycheck.gstatic.com"),
    "web": Esito(True, 46.2, "HTTP 204", 204),
}
NO = Esito(False, dettaglio="Nessuna risposta")
SALTATA = Esito(None, dettaglio="Saltata: il DNS non risponde")
ISOLATA = {"internet": NO, "dns": NO, "web": SALTATA}

SCENARI = {
    "nessuna": SANA,
    "lenta": SANA | {"internet": Esito(True, 480.0, "1.1.1.1")},
    "portale": SANA | {"internet": NO,
                       "web": Esito(False, 31.0, "HTTP 302", 302)},
    "scollegato": SANA | ISOLATA | {
        "rotta": Esito(False, dettaglio="Nessuna rotta predefinita"),
        "gateway": Esito(None, dettaglio="Nessun router da provare")},
    "gateway": SANA | ISOLATA | {"gateway": NO},
    "provider": SANA | ISOLATA,
    "dns": SANA | {"dns": NO, "web": SALTATA},
    "web": SANA | {"web": NO},
}
