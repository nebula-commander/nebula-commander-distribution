import base64
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packaging" / "repo"))
import build_update_manifest as bum  # noqa: E402

SHA = "c" * 64


def rel(version, **meta):
    return {"version": version, **meta,
            "assets": {"windows-amd64": {"url": f"https://github.com/nebula-commander/nebula-commander-distribution/releases/download/x-v{version}/f.msi", "sha256": SHA}}}


def test_newest_becomes_entry_and_rest_history():
    c = bum.assemble_components({"service": [rel("0.9.0"), rel("0.10.0"), rel("0.9.5"), rel("0.10.1")]})
    assert c["service"]["version"] == "0.10.1"
    assert [h["version"] for h in c["service"]["history"]] == ["0.10.0", "0.9.5", "0.9.0"]


def test_history_is_capped():
    items = [rel(f"0.1.{i}") for i in range(10)]
    c = bum.assemble_components({"app": items}, history_length=2)
    assert c["app"]["version"] == "0.1.9" and len(c["app"]["history"]) == 2


def test_versions_sort_numerically_not_lexically():
    c = bum.assemble_components({"app": [rel("0.9.0"), rel("0.10.0")]})
    assert c["app"]["version"] == "0.10.0"


def test_manifest_keeps_legacy_fields_and_adds_components():
    comps = bum.assemble_components({"service": [rel("0.10.0", api_version=2, min_app_api_version=1)]})
    m = bum.build_manifest("v0.9.3", {"NebulaCommander-windows-amd64.msi": SHA}, "2026-12-11T00:00:00Z", "d" * 40, 1, comps)
    assert m["schema"] == 1 and m["version"] == "0.9.3" and "windows-amd64" in m["assets"]
    assert m["components"]["service"]["version"] == "0.10.0"


def test_manifest_without_components_is_unchanged():
    m = bum.build_manifest("v0.9.3", {}, "2026-12-11T00:00:00Z", "d" * 40, 1)
    assert "components" not in m


def test_signed_manifest_with_components_verifies_with_the_client():
    ncclient = pytest.importorskip("ncclient.core.updates")
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat, PublicFormat

    priv = Ed25519PrivateKey.generate()
    pem = priv.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption())
    comps = bum.assemble_components({"service": [rel("0.10.0", api_version=2, min_app_api_version=1)]})
    m = bum.build_manifest("v0.9.3", {}, "2026-12-11T00:00:00Z", "d" * 40, 1, comps)
    body = (json.dumps(m, indent=2) + "\n").encode()
    sig = bum.sign(body, pem)
    pub = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    assert ncclient.verify_manifest(body, sig, [pub])["components"]["service"]["api_version"] == 2
