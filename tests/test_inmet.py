import io
import zipfile

import requests

from src.pipeline.bronze import inmet


def test_extrai_estacao_por_pedidos_parciais(tmp_path, monkeypatch):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("2015/INMET_N_PA_A201_X.CSV", b"a;b\r\n" * 1000)
        z.writestr("2015/INMET_N_PA_A999_Y.CSV", b"outra")
    dados = buffer.getvalue()

    def get(self, url, headers, **_):
        inicio, fim = map(int, headers["Range"][6:].split("-"))
        r = requests.Response()
        r.status_code, r._content = 206, dados[inicio : fim + 1]
        r.headers["Content-Range"] = f"bytes {inicio}-{fim}/{len(dados)}"
        return r

    monkeypatch.setattr(requests.Session, "get", get)
    with zipfile.ZipFile(inmet.ArquivoRemoto("http://x", requests.Session())) as z:
        membros = [n for n in z.namelist() if inmet.estacao_do_arquivo(n)]
        assert [inmet.estacao_do_arquivo(n) for n in membros] == ["A201"]
        inmet.extrair(z, membros[0], tmp_path / "a.csv")
    assert (tmp_path / "a.csv").read_bytes() == b"a;b\r\n" * 1000
