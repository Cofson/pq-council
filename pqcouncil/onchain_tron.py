"""Who holds a TRC-20 token's admin roles on TRON, read from chain state.

TRON's JSON-RPC answers eth_call, so role getters work as on Ethereum. A TRON
account, unlike an Ethereum EOA, can itself be a multisig: its owner and active
permissions list keys, weights and a threshold. Those are read through the
node's HTTP API (/wallet/getaccount). Every key is secp256k1.
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from dataclasses import asdict
from importlib import resources
from pathlib import Path

import yaml

from pqcouncil.keccak import selector
from pqcouncil.onchain import ROLE_GETTERS, Holder, Rpc, RpcError, TokenKeys, _addr_from_word, _call, _decode_string
from pqcouncil.onchain_solana import b58decode, b58encode


def to_base58(hex20: str) -> str:
    raw = bytes.fromhex("41" + hex20.removeprefix("0x")[-40:])
    return b58encode(raw + hashlib.sha256(hashlib.sha256(raw).digest()).digest()[:4])


def to_hex(addr: str) -> str:
    raw = b58decode(addr)
    if len(raw) != 25 or hashlib.sha256(hashlib.sha256(raw[:21]).digest()).digest()[:4] != raw[21:]:
        raise ValueError(f"bad TRON address {addr}")
    return "0x" + raw[1:21].hex()


def _post(base: str, path: str, body: dict) -> dict:
    """POST to the first of the comma-separated TRON node bases that answers; backs off on 429."""
    last: Exception | None = None
    for attempt in range(6):
        for b in [u.strip() for u in base.split(",") if u.strip()]:
            req = urllib.request.Request(b.rstrip("/") + path, data=json.dumps(body).encode(),
                                         headers={"content-type": "application/json", "user-agent": "pq-council"})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.loads(r.read())
            except OSError as e:
                last = e
        time.sleep(2 * (attempt + 1))
    raise RpcError(f"TRON HTTP API failed: {last}")


def classify(http: str, hex20: str, rpc: Rpc | None = None, depth: int = 0) -> Holder:
    b58 = to_base58(hex20)
    if _post(http, "/wallet/getcontract", {"value": b58, "visible": True}).get("bytecode"):
        if rpc is not None and depth < 2:
            # Multisig contracts on TRON follow the Ethereum ones (Gnosis MultiSigWallet, Safe).
            thr = _call(rpc, hex20, selector("required()"), "latest") or _call(rpc, hex20, selector("getThreshold()"), "latest")
            own = _call(rpc, hex20, selector("getOwners()"), "latest")
            if thr and len(thr) == 66 and own and len(own) >= 130 and int(own[2:66], 16) == 32:
                raw = own[2:]
                n = min(int(raw[64:128], 16), 50)
                owners = ["0x" + raw[128 + 64 * i + 24:128 + 64 * (i + 1)] for i in range(n)]
                h = Holder(b58, "safe", threshold=int(thr, 16),
                           owners=[classify(http, o, rpc, depth + 1) for o in owners])
                h.label = "multisig wallet"
                return h
            o = _addr_from_word(_call(rpc, hex20, selector("owner()"), "latest") or "")
            if o and o.lower() != hex20.lower():
                h = Holder(b58, "contract")
                h.controller = classify(http, o, rpc, depth + 1)
                return h
        return Holder(b58, "contract")
    acct = _post(http, "/wallet/getaccount", {"address": b58, "visible": True})
    if not acct:
        return Holder(b58, "eoa", revealed=False)  # not activated: no transaction yet
    perm = acct.get("owner_permission") or {}
    keys = perm.get("keys") or [{"address": b58, "weight": 1}]
    thr = int(perm.get("threshold", 1))
    if len(keys) == 1 and thr <= 1 and keys[0]["address"] == b58:
        return Holder(b58, "eoa", revealed=sent_transaction(acct))
    owners = []
    for k in keys:
        if k["address"] == b58:
            owners.append(Holder(k["address"], "eoa", revealed=None))
            continue
        # A key in a permission signs the account's transactions, so its own account may never send any.
        sub = _post(http, "/wallet/getaccount", {"address": k["address"], "visible": True})
        owners.append(Holder(k["address"], "eoa", revealed=True if sub and sent_transaction(sub) else None))
    h = Holder(b58, "safe", threshold=thr, owners=owners)
    h.label = "TRON account with multi-signature owner permission"
    return h


def sent_transaction(acct: dict) -> bool:
    """Has this TRON account paid for a transaction it sent (and so published its public key)?

    Bandwidth and energy are charged to the sender, so a recorded consumption time means the
    account has signed at least one transaction. Receiving TRX or tokens consumes nothing.
    """
    res = acct.get("account_resource") or {}
    return bool(acct.get("latest_opration_time") or acct.get("latest_consume_free_time")  # sic: TRON's spelling
                or acct.get("latest_consume_time") or res.get("latest_consume_time_for_energy"))


def load_targets(path: Path | None = None) -> list[dict]:
    text = (path.read_text(encoding="utf-8") if path else
            resources.files("pqcouncil.rules").joinpath("key_holders_tron.yaml").read_text(encoding="utf-8"))
    return (yaml.safe_load(text) or {}).get("tokens", [])


def read_token(rpc: Rpc, http: str, t: dict) -> TokenKeys:
    to = to_hex(t["address"])
    tk = TokenKeys(t["symbol"], "tron", t["address"])
    sym = _call(rpc, to, selector("symbol()"), "latest")
    got = _decode_string(sym) if sym and sym != "0x" else ""
    if got != t.get("expect_symbol", t["symbol"]):
        tk.error = f"symbol() returned {got!r}, expected {t.get('expect_symbol', t['symbol'])!r}; address not trusted"
        return tk
    seen: dict[str, Holder] = {}
    for g in t.get("getters", ROLE_GETTERS):
        a = _addr_from_word(_call(rpc, to, selector(g), "latest") or "")
        if a:
            tk.roles[g.removesuffix("()")] = seen.setdefault(a, classify(http, a, rpc))
    return tk


def snapshot(jsonrpc_url: str, http_url: str, targets: list[dict] | None = None) -> dict:
    rpc = Rpc(jsonrpc_url)
    rpc.pause = 0.5  # TronGrid rate-limits keyless clients
    block = int(rpc.call("eth_blockNumber", []), 16)
    out = {"chain": "tron", "block": block, "read_at": time.strftime("%Y-%m-%d", time.gmtime()), "tokens": {}}
    for t in targets if targets is not None else load_targets():
        try:
            tk = read_token(rpc, http_url, t)
        except (RpcError, OSError, ValueError, KeyError) as e:
            tk = TokenKeys(t["symbol"], "tron", t["address"], error=f"read failed: {e}")
        out["tokens"][tk.symbol] = asdict(tk)
    return out
