"""Search by meaning through Cloudflare Workers AI instead of local models: settings, the privacy gateway, Offline mode."""
import json

import httpx
import numpy as np
from fastapi.testclient import TestClient

from legalrag.config import Settings
from legalrag.main import create_app
from legalrag.retrieval.embedders import CloudflareEmbedder
from legalrag.retrieval.rerankers import LexicalReranker
from legalrag.state import build_context

H = {"Authorization": "Bearer test-token"}
ACCT = "0123456789abcdef0123456789abcdef"


def test_cloudflare_embeddings_choice_gateway_and_offline(tmp_path, pack_path, keys, monkeypatch):
    sent = []

    def handler(request: httpx.Request):
        sent.append((request.url.host, request.url.path, json.loads(request.content), request.headers.get("authorization")))
        n = len(json.loads(request.content)["text"])
        return httpx.Response(200, json={"success": True, "result": {"shape": [n, 1024], "data": [[0.5] * 1024 for _ in range(n)]}})

    s = Settings(data_dir=tmp_path / "d", lawpack_path=pack_path, lawpack_public_key_hex=keys[1], api_token="test-token", ner_enabled=False,
                 query_rewrite=False, embeddings_source="cloudflare")
    c = build_context(s, transport=httpx.MockTransport(handler))
    try:
        cl = TestClient(create_app(s, c))
        monkeypatch.setattr(type(c), "pack_embedder_id", lambda self: "bge-m3")   # the real pack holds bge-m3 vectors
        v = cl.get("/v1/compute", headers=H).json()
        assert v["source"] == "cloudflare" and not v["cloudflare_ready"] and v["ram_gb"]
        assert c.embedder() is None and isinstance(c.reranker(), LexicalReranker)       # no account yet: keyword search, no local models

        assert cl.post("/v1/compute", headers=H, json={"account": "nope"}).status_code == 422
        assert cl.post("/v1/compute", headers=H, json={"source": "local"}).status_code == 409   # models not installed
        v = cl.post("/v1/compute", headers=H, json={"account": ACCT, "token": "t" * 40}).json()
        assert v["cloudflare_ready"] and "t" * 40 not in json.dumps(v)                        # the token is never sent back

        c.db.set_settings({"mode": "hybrid"})
        emb = c.embedder()
        assert isinstance(emb, CloudflareEmbedder)
        vec = emb.embed(["سؤال [PERSON_1]"])
        assert vec.shape == (1, 1024) and abs(float(np.linalg.norm(vec[0])) - 1) < 1e-5
        host, path, body, auth = sent[-1]
        assert host == "api.cloudflare.com" and path == f"/client/v4/accounts/{ACCT}/ai/run/@cf/baai/bge-m3" and auth == "Bearer " + "t" * 40
        assert any(e["kind"] == "embed" and e["host"] == "api.cloudflare.com" for e in c.db.list_outbound())   # in the outbound log
        assert cl.post("/v1/compute/test", headers=H).json() == {"ok": True, "dimensions": 1024}

        c.db.set_settings({"mode": "offline"})
        n = len(sent)
        assert c.embedder() is None and len(sent) == n                                         # Offline: nothing is sent
        assert cl.post("/v1/compute/test", headers=H).status_code == 409
    finally:
        c.close()


def test_small_reranker_is_used_with_cloudflare_when_installed(tmp_path, pack_path, keys, monkeypatch):
    from legalrag import state as S
    from legalrag.retrieval.rerankers import BlendedReranker

    class FakeCE:   # stands for the downloaded MiniLM cross-encoder
        name = "mmarco-mMiniLMv2-L12-H384-v1"

        def __init__(self, *a, **k):
            pass

        def score(self, query, passages, case_id=None):
            return [0.9 if "مدة الاختبار" in p else 0.1 for p in passages]

    s = Settings(data_dir=tmp_path / "d", lawpack_path=pack_path, lawpack_public_key_hex=keys[1], api_token="test-token", ner_enabled=False,
                 query_rewrite=False, embeddings_source="cloudflare")
    c = build_context(s)
    try:
        assert isinstance(c.reranker(), LexicalReranker)                     # not installed: keyword ranking
        d = s.small_reranker_dir()
        d.mkdir(parents=True)
        (d / "config.json").write_text("{}")
        monkeypatch.setattr(S, "CrossEncoderReranker", FakeCE)
        r = c.reranker()
        assert isinstance(r, BlendedReranker)
        sc = r.score("ما هي مدة الاختبار؟", ["تحدد مدة الاختبار في ثلاثة أشهر", "يؤدى الأجر كل شهر"])
        assert sc[0] > sc[1] and 0 <= min(sc) and max(sc) <= 1
        v = TestClient(create_app(s, c)).get("/v1/compute", headers=H).json()
        assert v["small_reranker_installed"] and v["reranker"].startswith("mmarco")
    finally:
        c.close()


def test_models_can_be_installed_from_the_app(tmp_path, pack_path, keys, monkeypatch):
    import sys
    import time

    from legalrag import model_install as MI
    from legalrag.routers import compute as CR

    s = Settings(data_dir=tmp_path / "d", lawpack_path=pack_path, lawpack_public_key_hex=keys[1], api_token="test-token", ner_enabled=False,
                 query_rewrite=False, embeddings_source="cloudflare")
    c = build_context(s)
    MI._INSTALLERS.clear()
    target = s.small_reranker_dir()
    # stand-ins for "uv pip install" and "python -m legalrag.fetch_models --small-reranker": print progress, create the model folder
    fake = [("libraries", [sys.executable, "-c", "print('Resolved 12 packages')"]),
            ("models", [sys.executable, "-c", f"import pathlib;p=pathlib.Path(r'{target}');p.mkdir(parents=True);(p/'config.json').write_text('{{}}');print('Downloaded.')"])]
    monkeypatch.setattr(MI, "commands", lambda what: fake)
    try:
        cl = TestClient(create_app(s, c))
        c.db.set_settings({"mode": "offline"})
        assert cl.post("/v1/compute/install", headers=H, json={"what": "small"}).status_code == 409   # nothing downloaded offline
        c.db.set_settings({"mode": "hybrid"})
        monkeypatch.setattr(CR, "ram_gb", lambda: 8.0)
        assert cl.post("/v1/compute/install", headers=H, json={"what": "full"}).status_code == 409    # big models need 16 GB
        assert cl.post("/v1/compute/install", headers=H, json={"what": "small"}).status_code == 200
        for _ in range(100):
            j = cl.get("/v1/compute/install/job", headers=H).json()
            if j["state"] in ("done", "error"):
                break
            time.sleep(0.1)
        assert j["state"] == "done", j
        assert cl.get("/v1/compute", headers=H).json()["small_reranker_installed"]
    finally:
        c.close()


def test_offline_uses_the_local_model_when_it_is_installed(tmp_path, pack_path, keys, monkeypatch):
    from legalrag import state as S

    class FakeST:   # stands for bge-m3 on the computer
        location = "local"

        def __init__(self, embedder_id, model):
            self.embedder_id, self.model = embedder_id, model

    s = Settings(data_dir=tmp_path / "d", lawpack_path=pack_path, lawpack_public_key_hex=keys[1], api_token="test-token", ner_enabled=False,
                 query_rewrite=False, embeddings_source="cloudflare")
    c = build_context(s)
    try:
        monkeypatch.setattr(type(c), "pack_embedder_id", lambda self: "hash-ngram-v1")
        cl = TestClient(create_app(s, c))
        c.db.set_settings({"mode": "offline"})
        assert c.embedder() is None and cl.get("/v1/compute", headers=H).json()["searching_with"] == "keywords"   # nothing installed
        monkeypatch.setattr(type(c), "local_embedder_installed", lambda self: True)
        monkeypatch.setattr(S, "SentenceTransformerEmbedder", FakeST)
        monkeypatch.setattr(type(c), "_embedder_of_pack", lambda self: FakeST("bge-m3", "local-dir"))
        e = c.embedder()
        assert isinstance(e, FakeST) and e.location == "local"                                      # Offline: the local model
        assert cl.get("/v1/compute", headers=H).json()["searching_with"] == "local"
        c.db.set_settings({"mode": "hybrid", "cloudflare_account": ACCT})
        c.keys.set_secret("cloudflare_token", "t" * 40)
        assert isinstance(c.embedder(), CloudflareEmbedder)                                         # online: Cloudflare, as chosen
    finally:
        c.close()
