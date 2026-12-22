import pytest
from fastapi.testclient import TestClient
from netpulse.diagnosi import Esito, trova_causa
from netpulse.simula import NO, SANA, SCENARI
from netpulse.sonde import rotta_predefinita
from netpulse.web import app

TESTA = "Iface Destination Gateway Flags RefCnt Use Metric Mask MTU Window IRTT\n"


@pytest.mark.parametrize("nome", SCENARI)
def test_scenari(nome):
    assert trova_causa(SCENARI[nome]).causa == nome


def test_router_che_ignora_il_ping():
    assert trova_causa(SANA | {"gateway": NO}).causa == "nessuna"


def test_vpn_senza_router():
    prove = SCENARI["provider"] | {"gateway": Esito(None)}
    assert trova_causa(prove).causa == "provider"


def test_dns_non_provato():
    prove = SANA | {"dns": Esito(None), "web": NO}
    assert trova_causa(prove).causa == "incerta"


def test_rotta_con_metrica_minore():
    tabella = (TESTA
               + "wlan0 00000000 0100000A 0003 0 0 600 00000000 0 0 0\n"
               + "eth0 00000000 0101A8C0 0003 0 0 100 00000000 0 0 0\n")
    assert rotta_predefinita(tabella) == ("eth0", "192.168.1.1")


def test_senza_cache():
    client = TestClient(app)
    for url in ("/", "/static/app.js"):
        r = client.get(url)
        assert r.status_code == 200
        assert r.headers["cache-control"] == "no-cache"


def test_nessuna_rotta():
    assert rotta_predefinita(TESTA) is None
