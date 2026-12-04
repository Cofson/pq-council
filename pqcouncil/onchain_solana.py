"""Who holds a Solana SPL token's authorities, read from chain state.

For each mint in rules/key_holders_solana.yaml this reads the mint account
(jsonParsed): mint authority, freeze authority, and for Token-2022 mints the
extension authorities (permanent delegate, pause, metadata update, ...). The
symbol is checked first, from the Token-2022 metadata extension or the
Metaplex metadata account.

Each authority is classified by whether its address is a point on the Ed25519
curve. On-curve addresses are public keys: one Ed25519 key, exposed from the
start because a Solana address is the public key itself. Off-curve addresses
are program-derived (PDAs) and have no private key; they are controlled by the
program that owns the account (for example a Squads multisig).
"""

from __future__ import annotations

import base64
import hashlib
import time
from dataclasses import asdict
from importlib import resources
from pathlib import Path

import yaml

from pqcouncil.onchain import Holder, Rpc, RpcError, TokenKeys

_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
METAPLEX = "metaqbxxUerdq28cj1RbAWkYQm3ybzjb6a8bt518x1s"
KNOWN_PROGRAMS = {
    "SQDS4ep65T869zMMBKyuUq6SqBnvbBXCLVHNLpopbiTnN": "Squads v4 multisig",
    "SMPLecH534NA9acpos4G6x7uf3LWbCAwZQE9e8ZekMu": "Squads v3 multisig",
    "11111111111111111111111111111111": "System Program",
}


def b58decode(s: str) -> bytes:
    n = 0
    for c in s:
        n = n * 58 + _B58.index(c)
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    return b"\0" * (len(s) - len(s.lstrip("1"))) + raw


def b58encode(b: bytes) -> str:
    n = int.from_bytes(b, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = _B58[r] + out
    return "1" * (len(b) - len(b.lstrip(b"\0"))) + out


# Ed25519 point decompression (RFC 8032, 5.1.3), only to tell keys from PDAs.
_P = 2**255 - 19
_D = (-121665 * pow(121666, _P - 2, _P)) % _P
_I = pow(2, (_P - 1) // 4, _P)


def on_curve(addr: str) -> bool:
    b = b58decode(addr)
    if len(b) != 32:
        return False
    y = int.from_bytes(b, "little") & ((1 << 255) - 1)
    if y >= _P:
        return False
    x2 = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    if x2 == 0:
        return not (b[31] >> 7)
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P:
        x = x * _I % _P
    return (x * x - x2) % _P == 0


def find_pda(seeds: list[bytes], program: str) -> str:
    prog = b58decode(program)
    for bump in range(255, -1, -1):
        h = hashlib.sha256(b"".join(seeds) + bytes([bump]) + prog + b"ProgramDerivedAddress").digest()
        cand = b58encode(h)
        if not on_curve(cand):
            return cand
    raise ValueError("no PDA")


def _metaplex_symbol(rpc: Rpc, mint: str) -> str:
    pda = find_pda([b"metadata", b58decode(METAPLEX), b58decode(mint)], METAPLEX)
    acct = rpc.call("getAccountInfo", [pda, {"encoding": "base64"}])["value"]
    if not acct:
        return ""
    data = base64.b64decode(acct["data"][0])
    off = 1 + 32 + 32
    n = int.from_bytes(data[off:off + 4], "little")
    off += 4 + n
    n = int.from_bytes(data[off:off + 4], "little")
    return data[off + 4:off + 4 + n].decode("utf-8", "replace").rstrip("\0").strip()


def classify(rpc: Rpc, addr: str) -> Holder:
    if on_curve(addr):
        return Holder(addr, "solana-key", revealed=True)
    acct = rpc.call("getAccountInfo", [addr, {"encoding": "base64"}])["value"]
    owner = acct["owner"] if acct else ""
    h = Holder(addr, "pda")
    h.label = KNOWN_PROGRAMS.get(owner, owner)
    return h


def load_targets(path: Path | None = None) -> list[dict]:
    text = (path.read_text(encoding="utf-8") if path else
            resources.files("pqcouncil.rules").joinpath("key_holders_solana.yaml").read_text(encoding="utf-8"))
    return (yaml.safe_load(text) or {}).get("tokens", [])


def read_mint(rpc: Rpc, t: dict) -> TokenKeys:
    tk = TokenKeys(t["symbol"], "solana", t["mint"])
    acct = rpc.call("getAccountInfo", [t["mint"], {"encoding": "jsonParsed"}])["value"]
    if not acct or acct["data"]["parsed"]["type"] != "mint":
        tk.error = "not a mint account"
        return tk
    info = acct["data"]["parsed"]["info"]
    exts = {e["extension"]: e.get("state", {}) for e in info.get("extensions", [])}
    sym = exts.get("tokenMetadata", {}).get("symbol") or _metaplex_symbol(rpc, t["mint"])
    if sym != t.get("expect_symbol", t["symbol"]):
        tk.error = f"symbol {sym!r}, expected {t.get('expect_symbol', t['symbol'])!r}; mint not trusted"
        return tk
    seen: dict[str, Holder] = {}

    def add(role: str, a: str | None) -> None:
        if a:
            tk.roles[role] = seen.setdefault(a, classify(rpc, a))

    add("mint authority", info.get("mintAuthority"))
    add("freeze authority", info.get("freezeAuthority"))
    for ext, key in [("permanentDelegate", "delegate"), ("pausableConfig", "authority"),
                     ("transferHook", "authority"), ("confidentialTransferMint", "authority"),
                     ("metadataPointer", "authority"), ("tokenMetadata", "updateAuthority"),
                     ("defaultAccountState", "authority"), ("transferFeeConfig", "transferFeeConfigAuthority")]:
        if ext in exts:
            add(f"{ext} {key}", exts[ext].get(key))
    if acct["owner"].startswith("TokenzQd"):
        tk.note = "Token-2022 mint"
    return tk


def snapshot(rpc_url: str, targets: list[dict] | None = None) -> dict:
    rpc = Rpc(rpc_url)
    slot = rpc.call("getSlot", [])
    out = {"chain": "solana", "slot": slot, "read_at": time.strftime("%Y-%m-%d", time.gmtime()), "tokens": {}}
    for t in targets if targets is not None else load_targets():
        try:
            tk = read_mint(rpc, t)
        except (RpcError, OSError, ValueError, KeyError, TypeError) as e:
            tk = TokenKeys(t["symbol"], "solana", t["mint"], error=f"read failed: {e}")
        out["tokens"][tk.symbol] = asdict(tk)
    return out
