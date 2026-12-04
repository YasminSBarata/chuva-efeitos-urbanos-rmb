import struct

import pytest
import requests

from src.pipeline import manifest


@pytest.fixture
def raiz(tmp_path, monkeypatch):
    monkeypatch.setattr(manifest, "RAIZ", tmp_path.resolve())
    monkeypatch.setattr(manifest, "MANIFESTO", tmp_path / "manifest.csv")
    return tmp_path


def coletar(raiz, conteudo=b"abc", force=False):
    r = manifest.Relatorio()
    manifest.coletar_arquivo(r, "x", raiz / "a.bin", "u", "BIN",
                             lambda d: d.write_bytes(conteudo), lambda d: (1, 1), force)
    return r


def test_hash(raiz):
    (raiz / "a").write_bytes(b"abc")
    assert manifest.sha256(raiz / "a").startswith("ba7816bf8f01cfea")


def test_pula_e_substitui_sem_duplicar(raiz):
    assert coletar(raiz).baixados == 1
    assert coletar(raiz).pulados == 1
    assert coletar(raiz, b"novo", force=True).baixados == 1
    assert len(manifest.ler()) == 1


def test_hash_divergente_nao_sobrescreve(raiz):
    coletar(raiz)
    (raiz / "a.bin").write_bytes(b"corrompido")
    assert len(coletar(raiz).erros) == 1
    assert (raiz / "a.bin").read_bytes() == b"corrompido"


def test_falha_no_download_nao_deixa_arquivo(raiz, monkeypatch):
    def falha(*a, **k):
        raise requests.ConnectionError("sem rede")

    monkeypatch.setattr(requests, "get", falha)
    monkeypatch.setattr(manifest.time, "sleep", lambda s: None)
    with pytest.raises(RuntimeError):
        manifest.baixar("http://x", raiz / "b")
    assert not list(raiz.glob("b*"))


def test_volume_dbc(tmp_path):
    cabecalho = bytes(4) + struct.pack("<IH", 7, 32 + 2 * 32 + 1) + bytes(22)
    (tmp_path / "t.dbc").write_bytes(cabecalho + b"A" * 64 + b"\r" + b"lixo")
    assert manifest.volume_dbc(tmp_path / "t.dbc") == (7, 2)
