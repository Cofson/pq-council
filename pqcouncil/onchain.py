"""Who holds an issuer's admin keys, read from chain state over JSON-RPC.

For each token in rules/key_holders.yaml this asks the token contract a fixed set
of common role getters (owner(), masterMinter(), ...) and reads the proxy-admin
storage slots. Every address found is classified: an externally owned account
(one secp256k1 key; "revealed" once it has sent a transaction), an EIP-7702
delegated account (still one secp256k1 key), a Safe multisig (its threshold and
owners, each classified the same way), a timelock (its delay), or another
contract (followed through its own owner() once).

The result is a JSON snapshot with the block number it was read at. It records
facts about keys; it does not judge the people or companies behind them.
"""

from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import asdict, dataclass, field
from importlib import resources
from pathlib import Path

import yaml

from pqcouncil.keccak import keccak256, selector

# Role getters tried on every token. A getter that reverts or returns zero is skipped.
ROLE_GETTERS = [
    "owner()", "admin()", "defaultAdmin()", "masterMinter()", "minter()", "pauser()", "blacklister()",
    "rescuer()", "supplyController()", "assetProtectionRole()", "governance()", "guardian()",
]
# Proxy admin storage slots: EIP-1967 and the older ZeppelinOS AdminUpgradeabilityProxy.
ADMIN_SLOTS = {
    "proxy admin (EIP-1967)": hex(int.from_bytes(keccak256(b"eip1967.proxy.admin"), "big") - 1),
    "proxy admin (ZeppelinOS)": "0x" + keccak256(b"org.zeppelinos.proxy.admin").hex(),
}
ZERO = "0x" + "0" * 40
NOTE = ("A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: "
        "secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is "
        "the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock "
        "gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived "
        "address has no key of its own; its exposure is that of whoever controls the program.")


class RpcError(RuntimeError):
    pass


class Rpc:
    """JSON-RPC over HTTP. `url` may list several endpoints separated by commas; on an HTTP or
    network error the next one is tried, so one rate-limited public node does not stop a run."""

    def __init__(self, url: str, timeout: float = 30.0):
        self.urls = [u.strip() for u in url.split(",") if u.strip()]
        self.timeout, self._id, self._i = timeout, 0, 0
        self.pause = 0.0  # seconds to wait before each call (for rate-limited public nodes)

    def call(self, method: str, params: list):
        self._id += 1
        body = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}).encode()
        last: Exception | None = None
        if self.pause:
            time.sleep(self.pause)
        for attempt in range(3 * len(self.urls) + 2):
            url = self.urls[self._i % len(self.urls)]
            req = urllib.request.Request(url, data=body, headers={"content-type": "application/json",
                                                                   "user-agent": "pq-council"})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    out = json.loads(r.read())
                break
            except (OSError, ValueError) as e:
                last = e
                self._i += 1
                time.sleep(min(8, 1.0 * (attempt + 1)))
        else:
            raise RpcError(f"all endpoints failed: {last}")
        if "error" in out:
            raise RpcError(str(out["error"]))
        return out["result"]


@dataclass
class Holder:
    address: str
    kind: str  # eoa | eip7702 | safe | timelock | contract
    revealed: bool | None = None  # EOAs: has the key signed a transaction (nonce > 0)?
    threshold: int | None = None
    owners: list["Holder"] = field(default_factory=list)
    delay_seconds: int | None = None
    controller: "Holder | None" = None  # another contract's owner(), followed once
    label: str = ""  # "Safe multisig" or "multisig wallet" for kind == "safe"
    proposers: list["Holder"] = field(default_factory=list)  # timelocks: who can schedule a change
    executors: list["Holder"] = field(default_factory=list)  # timelocks: who can execute a scheduled change
    cancellers: list["Holder"] = field(default_factory=list)  # timelocks: who can cancel one
    weights: list[int] = field(default_factory=list)  # weighted multisigs: one weight per owner

    def summary(self) -> str:
        if self.kind == "eoa":
            if self.revealed is None:
                return "single key (account)"
            return "single key (EOA, " + ("key revealed on-chain" if self.revealed else "no transaction sent yet") + ")"
        if self.kind == "solana-key":
            return "single key (Ed25519; on Solana the address is the public key)"
        if self.kind == "pda":
            return "program-derived address, no private key; controlled by " + (self.label or "a program")
        if self.kind == "anyone":
            return "anyone (address zero)"
        if self.kind == "eip7702":
            return "single key (EOA with EIP-7702 delegation)"
        if self.kind == "safe":
            eoas = sum(1 for o in self.owners if o.kind in ("eoa", "eip7702", "solana-key"))
            if self.owners and all(o.kind == "unknown" for o in self.owners):
                who = f"{len(self.owners)} signers" if self.weights else f"{len(self.owners)} owners"
                if self.weights:
                    return (f"{self.label or 'weighted multisig'}, quorum {self.threshold} of total weight "
                            f"{sum(self.weights)} across {who} (not classified this deep)")
                return f"{self.label or 'Safe multisig'}, {self.threshold} of {len(self.owners)} ({who} not classified this deep)"
            if self.weights:
                return (f"{self.label or 'weighted multisig'}, quorum {self.threshold} of total weight "
                        f"{sum(self.weights)} across {len(self.owners)} signers ({eoas} are single keys)")
            return (f"{self.label or 'Safe multisig'}, {self.threshold} of {len(self.owners)} "
                    f"({eoas} owners are single keys)")
        if self.kind == "timelock":
            d = self.delay_seconds or 0
            s = f"{d // 86400} d" if d >= 86400 else f"{d // 3600} h" if d >= 3600 else f"{d} s"
            inner = f"; controlled by {self.controller.summary()}" if self.controller else ""
            for word, group in (("proposers", self.proposers), ("executors", self.executors),
                                ("cancellers", self.cancellers)):
                if group:
                    inner += f"; {word}: " + _group_summary(group)
            return f"timelock (delay {s}){inner}"
        inner = f"; its owner is {self.controller.summary()}" if self.controller else ""
        return f"contract{inner}"


@dataclass
class TokenKeys:
    symbol: str
    chain: str
    token: str
    roles: dict[str, Holder] = field(default_factory=dict)
    error: str = ""
    note: str = ""


def _addr_from_word(word: str) -> str | None:
    if not word or word == "0x" or len(word) < 66:
        return None
    w = word[2:]
    if int(w[:24] or "0", 16) != 0:  # not an address-shaped return value
        return None
    a = "0x" + w[24:64]
    return None if a == ZERO else a


def _is_word(v: str | None) -> bool:
    return bool(v) and len(v) == 66


def _call(rpc: Rpc, to: str, data: str, block: str) -> str | None:
    try:
        return rpc.call("eth_call", [{"to": to, "data": data}, block])
    except RpcError:
        return None


def _decode_string(word: str) -> str:
    raw = bytes.fromhex(word[2:])
    if len(raw) >= 96 and int.from_bytes(raw[:32], "big") == 32:
        n = int.from_bytes(raw[32:64], "big")
        return raw[64:64 + n].decode("utf-8", "replace")
    return raw.rstrip(b"\0").decode("utf-8", "replace")  # bytes32 symbols (e.g. old tokens)


def _group_summary(group: list[Holder]) -> str:
    """Summarise a timelock role group, collapsing repeats (cancellers are often the proposers again)."""
    out: list[str] = []
    for h in group:
        s = h.summary()
        if s not in out:
            out.append(s)
    return ", ".join(out)


def _addr_array(word: str | None) -> list[str]:
    """Decode an ABI-encoded address[] return value."""
    if not word or len(word) < 130 or int(word[2:66], 16) != 32:
        return []
    raw = word[2:]
    n = int(raw[64:128], 16)
    return ["0x" + raw[128 + 64 * i + 24:128 + 64 * (i + 1)] for i in range(min(n, 50))]


def _ripple_multisign(rpc: Rpc, addr: str, block: str, depth: int) -> Holder | None:
    """Ripple's MultiSign (RLUSD): weighted signers that sign off-chain; quorum() and signers()."""
    q = _call(rpc, addr, selector("quorum()"), block)
    signers = _addr_array(_call(rpc, addr, selector("signers()"), block)) if _is_word(q) else []
    if not signers:
        return None
    weights = []
    for a in signers:
        w = _call(rpc, addr, selector("signerWeight(address)") + "0" * 24 + a[2:], block)
        weights.append(int(w, 16) if _is_word(w) else 0)
    sub = [classify(rpc, a, block, depth + 1) if depth < 2 else Holder(a, "unknown") for a in signers]
    for o in sub:  # signatures travel inside execute() calldata, so a nonce of 0 does not mean unrevealed
        if o.kind == "eoa" and o.revealed is False:
            o.revealed = None
    h = Holder(addr, "safe", threshold=int(q, 16), owners=sub, weights=weights)
    h.label = "Ripple MultiSign (weighted)"
    return h


def classify(rpc: Rpc, addr: str, block: str, depth: int = 0) -> Holder:
    code = rpc.call("eth_getCode", [addr, block])
    if code in ("0x", "0x0", None):
        nonce = int(rpc.call("eth_getTransactionCount", [addr, block]), 16)
        return Holder(addr, "eoa", revealed=nonce > 0)
    if code.lower().startswith("0xef0100"):
        return Holder(addr, "eip7702", revealed=True)
    ms = _ripple_multisign(rpc, addr, block, depth)
    if ms:
        return ms
    thr = _call(rpc, addr, selector("getThreshold()"), block)
    multisig = "Safe multisig"
    if not _is_word(thr):  # Gnosis MultiSigWallet (pre-Safe), e.g. Tether's owner
        thr, multisig = _call(rpc, addr, selector("required()"), block), "multisig wallet"
    own = _call(rpc, addr, selector("getOwners()"), block)
    if _is_word(thr) and own and len(own) >= 130 and int(own[2:66], 16) == 32:
        raw = own[2:]
        n = int(raw[64:128], 16)
        owners = ["0x" + raw[128 + 64 * i + 24:128 + 64 * (i + 1)] for i in range(min(n, 50))]
        sub = [classify(rpc, o, block, depth + 1) if depth < 2 else Holder(o, "unknown") for o in owners]
        h = Holder(addr, "safe", threshold=int(thr, 16), owners=sub)
        h.label = multisig
        return h
    delay = _call(rpc, addr, selector("getMinDelay()"), block) or _call(rpc, addr, selector("delay()"), block)
    if _is_word(delay):
        h = Holder(addr, "timelock", delay_seconds=int(delay, 16))
        o = _addr_from_word(_call(rpc, addr, selector("owner()"), block) or "") if depth < 2 else None
        if o and o.lower() != addr.lower():
            h.controller = classify(rpc, o, block, depth + 1)
        return h
    h = Holder(addr, "contract")
    if depth < 2:
        o = _addr_from_word(_call(rpc, addr, selector("owner()"), block) or "")
        if o and o.lower() != addr.lower():
            h.controller = classify(rpc, o, block, depth + 1)
    return h


def load_targets(path: Path | None = None, chain: str = "ethereum") -> list[dict]:
    name = "key_holders.yaml" if chain == "ethereum" else f"key_holders_{chain}.yaml"
    text = (path.read_text(encoding="utf-8") if path else
            resources.files("pqcouncil.rules").joinpath(name).read_text(encoding="utf-8"))
    return (yaml.safe_load(text) or {}).get("tokens", [])


# Role names whose keccak256 is the AccessControl role id; anything else is shown by its hash.
ROLE_NAMES = ["MINTER_ROLE", "BURNER_ROLE", "PAUSER_ROLE", "UPGRADER_ROLE", "FREEZER_ROLE", "CLAWBACKER_ROLE",
              "MINT_ROLE", "BURN_ROLE", "PAUSE_ROLE", "FREEZE_ROLE", "BLACKLISTER_ROLE", "ALLOWLIST_ROLE",
              "CONFIGURER_ROLE", "FACILITATOR_MANAGER_ROLE", "BUCKET_MANAGER_ROLE", "PROPOSER_ROLE",
              "EXECUTOR_ROLE", "CANCELLER_ROLE", "TIMELOCK_ADMIN_ROLE", "LIST_CONFIGURER_ROLE", "ADMIN_ROLE",
              "OPERATOR_ROLE", "MANAGER_ROLE", "SANCTIONS_ROLE", "GUARDIAN_ROLE", "RESCUER_ROLE",
              "ASSET_PROTECTION_ROLE",
              # Paxos (PYUSD, USDG, PAXG): supply control and the USDG rewards facets.
              "SUPPLY_CONTROLLER_ROLE", "SUPPLY_CONTROLLER_MANAGER_ROLE", "TOKEN_CONTRACT_ROLE",
              "MULT_ADMIN_ROLE", "MULT_RATE_ROLE", "PAYOUT_GROUP_ADMIN_ROLE", "PAYOUT_GROUP_REGISTRAR_ROLE",
              "CLAIM_ADMIN_ROLE", "CLAIM_OPERATOR_ROLE",
              # Ripple's RLUSD names its roles without the _ROLE suffix.
              "MINTER", "BURNER", "PAUSER", "UPGRADER", "CLAWBACKER"]
_ROLE_BY_ID = {"0x" + "00" * 32: "DEFAULT_ADMIN_ROLE"} | {"0x" + keccak256(n.encode()).hex(): n for n in ROLE_NAMES}
ROLE_GRANTED = "0x" + keccak256(b"RoleGranted(bytes32,address,address)").hex()
RELY = "0x" + keccak256(b"Rely(address)").hex()
# Older Maker contracts (DAI) log rely() through an anonymous LogNote whose first topic is the selector.
RELY_NOTE = selector("rely(address)") + "0" * 56


def _etherscan_logs(address: str, topic0: str, start: int, end: int, chainid: int = 1) -> list[dict]:
    """Logs from Etherscan's API (chain 1), which serves whole-history ranges that public RPCs refuse."""
    import os
    import urllib.parse

    key = os.environ.get("ETHERSCAN_API_KEY", "")
    out: list[dict] = []
    lo = start
    while True:
        q = urllib.parse.urlencode({"chainid": chainid, "module": "logs", "action": "getLogs", "address": address,
                                    "fromBlock": lo, "toBlock": end, "topic0": topic0, "page": 1,
                                    "offset": 1000, "apikey": key})
        req = urllib.request.Request(f"https://api.etherscan.io/v2/api?{q}", headers={"user-agent": "pq-council"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read())
        res = data.get("result")
        if data.get("status") != "1":
            if isinstance(res, list) or "No records" in str(data.get("message", "")):
                return out
            raise RpcError(f"etherscan: {data.get('message')} {res}")
        out += res
        if len(res) < 1000:
            return out
        lo = int(res[-1]["blockNumber"], 16)  # next page starts at the last block (duplicates are harmless)
        time.sleep(0.25)


def _logs(rpc: Rpc, address: str, topics: list, start: int, end: int) -> list[dict]:
    """Whole-history logs for one topic0. Needs ETHERSCAN_API_KEY: public RPC nodes cap eth_getLogs ranges."""
    import os

    if not os.environ.get("ETHERSCAN_API_KEY"):
        raise LogsUnavailable("members are listed from event logs, and no log source (ETHERSCAN_API_KEY) was set for this snapshot")
    return _etherscan_logs(address, topics[0], start, end, getattr(rpc, "chainid", 1))


class LogsUnavailable(RuntimeError):
    pass


def enumerable_members(rpc: Rpc, address: str, block: str) -> dict[str, list[str]]:
    """AccessControlEnumerable: getRoleMemberCount / getRoleMember for known role ids (no logs needed)."""
    out: dict[str, list[str]] = {}
    for role_id, name in _ROLE_BY_ID.items():
        n = _call(rpc, address, selector("getRoleMemberCount(bytes32)") + role_id[2:], block)
        if not _is_word(n) or int(n, 16) == 0 or int(n, 16) > 50:
            continue
        for i in range(int(n, 16)):
            a = _call(rpc, address, selector("getRoleMember(bytes32,uint256)") + role_id[2:] + f"{i:064x}", block)
            if _is_word(a):
                out.setdefault(name, []).append("0x" + a[-40:])
    return out


def role_members(rpc: Rpc, address: str, start: int, block: str) -> dict[str, list[str]]:
    """Current AccessControl members, from RoleGranted logs confirmed with hasRole()."""
    cands: dict[str, set[str]] = {}
    for log in _logs(rpc, address, [ROLE_GRANTED], start, int(block, 16)):
        cands.setdefault(log["topics"][1], set()).add("0x" + log["topics"][2][-40:])
    out: dict[str, list[str]] = {}
    for role, accts in cands.items():
        for a in sorted(accts):
            r = _call(rpc, address, selector("hasRole(bytes32,address)") + role[2:] + "0" * 24 + a[2:], block)
            if _is_word(r) and int(r, 16) == 1:
                out.setdefault(_ROLE_BY_ID.get(role, "role " + role[:10] + "…"), []).append(a)
    return out


def ward_members(rpc: Rpc, address: str, start: int, block: str) -> list[str]:
    """Current Maker-style wards, from Rely / LogNote(rely) logs confirmed with wards(addr) == 1."""
    end = int(block, 16)
    cands = {"0x" + log["topics"][1][-40:] for log in _logs(rpc, address, [RELY], start, end)}
    cands |= {"0x" + log["topics"][2][-40:] for log in _logs(rpc, address, [RELY_NOTE], start, end)
              if len(log["topics"]) > 2}
    out = []
    for a in sorted(cands):
        r = _call(rpc, address, selector("wards(address)") + "0" * 24 + a[2:], block)
        if _is_word(r) and int(r, 16) == 1:
            out.append(a)
    return out


def _add_members(tk: "TokenKeys", role: str, members: list[str], rpc: Rpc, block: str, seen: dict) -> None:
    for i, a in enumerate(members, 1):
        key = role if len(members) == 1 else f"{role} ({i}/{len(members)})"
        if a == ZERO:
            tk.roles[key] = Holder(a, "anyone")
            continue
        tk.roles[key] = seen.setdefault(a.lower(), classify(rpc, a, block))


def read_token(rpc: Rpc, t: dict, block: str) -> TokenKeys:
    tk = TokenKeys(t["symbol"], t.get("chain", "ethereum"), t["address"])
    sym = _call(rpc, t["address"], selector("symbol()"), block)
    got = _decode_string(sym) if sym and sym != "0x" else ""
    if got != t.get("expect_symbol", t["symbol"]):
        tk.error = f"symbol() returned {got!r}, expected {t.get('expect_symbol', t['symbol'])!r}; address not trusted"
        return tk
    seen: dict[str, Holder] = {}
    for g in t.get("getters", ROLE_GETTERS):
        a = _addr_from_word(_call(rpc, t["address"], selector(g), block) or "")
        if a:
            tk.roles[g.removesuffix("()")] = seen.setdefault(a.lower(), classify(rpc, a, block))
    for name, slot in ADMIN_SLOTS.items():
        a = _addr_from_word(rpc.call("eth_getStorageAt", [t["address"], slot, block]))
        if a:
            tk.roles[name] = seen.setdefault(a.lower(), classify(rpc, a, block))
    reg, start = t.get("registry"), int(t.get("from_block", 0))
    try:
        if reg == "accesscontrol":
            members = enumerable_members(rpc, t["address"], block) or role_members(rpc, t["address"], start, block)
            for role, ms in members.items():
                _add_members(tk, role, ms, rpc, block, seen)
        elif reg == "wards":
            _add_members(tk, "ward", ward_members(rpc, t["address"], start, block), rpc, block, seen)
        # Who can schedule, execute and cancel changes on each OpenZeppelin timelock in the tree.
        if start:
            fill_timelocks(rpc, list(seen.values()), start, block)
    except LogsUnavailable as e:
        tk.note = f"role registry not listed: {e}"
    return tk


TIMELOCK_GROUPS = (("PROPOSER_ROLE", "proposers"), ("EXECUTOR_ROLE", "executors"), ("CANCELLER_ROLE", "cancellers"))


def _walk(holders: list[Holder]):
    for h in holders:
        yield h
        yield from _walk(h.owners + h.proposers + h.executors + h.cancellers + ([h.controller] if h.controller else []))


def fill_timelocks(rpc: Rpc, holders: list[Holder], start: int, block: str) -> None:
    """Fill proposers, executors and cancellers of every timelock reachable from these holders.

    Timelocks governed by owner() (e.g. Maker's pause) have a controller instead and are skipped.
    """
    cache: dict[str, dict[str, list[str]]] = {}
    for h in list(_walk(holders)):
        if h.kind != "timelock" or h.controller or h.proposers:
            continue
        key = h.address.lower()
        if key not in cache:
            cache[key] = enumerable_members(rpc, h.address, block) or role_members(rpc, h.address, start, block)
        for role, attr in TIMELOCK_GROUPS:
            members = cache[key].get(role, [])
            setattr(h, attr, [classify(rpc, a, block, 1) if a != ZERO else Holder(a, "anyone") for a in members])


CHAIN_IDS = {"ethereum": 1, "bnb": 56}
CHAIN_NAMES = {"ethereum": "Ethereum", "solana": "Solana", "tron": "TRON", "bnb": "BNB Chain"}


def snapshot(rpc_url: str, targets: list[dict] | None = None, chain: str = "ethereum") -> dict:
    rpc = Rpc(rpc_url)
    rpc.chainid = CHAIN_IDS[chain]
    # A few blocks behind the head, so every node behind a load-balanced public RPC has it.
    block = hex(int(rpc.call("eth_blockNumber", []), 16) - 8)
    out = {"chain": chain, "block": int(block, 16), "read_at": time.strftime("%Y-%m-%d", time.gmtime()),
           "tokens": {}}
    for t in targets if targets is not None else load_targets(chain=chain):
        try:
            tk = read_token(rpc, t, block)
        except (RpcError, OSError, ValueError) as e:  # one bad token must not lose the rest
            tk = TokenKeys(t["symbol"], chain, t["address"], error=f"read failed: {e}")
        out["tokens"][tk.symbol] = asdict(tk)
    bridges = read_bridges(rpc, block, chain)
    if bridges:
        out["bridges"] = bridges
    return out


def _uint(word: str | None) -> int | None:
    return int(word, 16) if _is_word(word) else None


def read_bridges(rpc: Rpc, block: str, chain: str = "ethereum", entries: list[dict] | None = None) -> dict:
    """Security track V3.0: signer thresholds that bridges keep on-chain (rules/bridges.yaml `onchain`).

    Readers:
    - `cctp-attestable`: Circle's MessageTransmitter exposes signatureThreshold(),
      getNumEnabledAttesters() and attesterManager() (Attestable.sol).
    - `wormhole-core`: the Wormhole core contract exposes getCurrentGuardianSetIndex() and
      getGuardianSet(index); a VAA needs signatures from a quorum of the set, computed as
      floor(2n/3) + 1 (13 of 19).
    - `ccip-committee`: a Chainlink CCIP v2.0 CommitteeVerifier exposes getAllSignatureConfigs(), one
      (source chain, threshold, signers) entry per source chain (SignatureQuorumValidator.sol). When
      the listed address is a VersionedVerifierResolver, its getAllInboundImplementations() gives the
      verifier contracts, which are read instead.
    - `layerzero-oft`: LayerZero V2 has no protocol-wide signer set; each application (OApp) picks
      its own DVNs per route. For each application listed under `apps`, the EndpointV2 gives the
      receive library for the route (getReceiveLibrary) and the effective ULN config
      (getConfig(oapp, lib, eid, 2)): block confirmations, the required DVNs and a threshold of
      optional DVNs. All of them must or may attest before a message is delivered.
    A failed call leaves the field empty.
    """
    if entries is None:
        from importlib import resources

        import yaml
        entries = yaml.safe_load(resources.files("pqcouncil.rules").joinpath("bridges.yaml").read_text())["bridges"]
    out: dict = {}
    for b in entries:
        oc = b.get("onchain") or {}
        if oc.get("chain") != chain or oc.get("reader") not in ("cctp-attestable", "wormhole-core", "ccip-committee", "layerzero-oft"):
            continue
        to = oc["contract"]
        if oc["reader"] == "wormhole-core":
            out[b["id"]] = _read_wormhole(rpc, to, block)
            continue
        if oc["reader"] == "ccip-committee":
            out[b["id"]] = _read_ccip_committee(rpc, to, block)
            continue
        if oc["reader"] == "layerzero-oft":
            out[b["id"]] = {"endpoint": to, "apps": [_read_layerzero_app(rpc, to, a, block) for a in oc.get("apps") or []]}
            continue
        mgr = _addr_from_word(_call(rpc, to, selector("attesterManager()"), block) or "")
        out[b["id"]] = {
            "contract": to,
            "signature_threshold": _uint(_call(rpc, to, selector("signatureThreshold()"), block)),
            "enabled_attesters": _uint(_call(rpc, to, selector("getNumEnabledAttesters()"), block)),
            "attester_manager": asdict(classify(rpc, mgr, block)) if mgr else None,
        }
    return out


def _guardian_keys(ret: str | None) -> list[str] | None:
    """Decode getGuardianSet's return value: a tuple (address[] keys, uint32 expirationTime)."""
    if not ret or len(ret) < 2 + 64 * 4:
        return None
    words = [ret[2 + i:2 + i + 64] for i in range(0, len(ret) - 2, 64)]
    try:
        t = int(words[0], 16) // 32                 # offset of the tuple
        k = t + int(words[t], 16) // 32             # offset of keys, relative to the tuple
        n = int(words[k], 16)
        if n > 256 or k + n >= len(words):
            return None
        return ["0x" + w[24:] for w in words[k + 1:k + 1 + n]]
    except (ValueError, IndexError):
        return None


def _signature_configs(ret: str | None) -> list[dict] | None:
    """Decode getAllSignatureConfigs(): (uint64 sourceChainSelector, uint8 threshold, address[] signers)[]."""
    if not ret or len(ret) < 2 + 64 * 2:
        return None
    w = [int(ret[2 + i:2 + i + 64], 16) for i in range(0, len(ret) - 2, 64)]
    hexw = [ret[2 + i:2 + i + 64] for i in range(0, len(ret) - 2, 64)]
    try:
        a = w[0] // 32
        n = w[a]
        if n > 1024:
            return None
        out = []
        for i in range(n):
            s = a + 1 + w[a + 1 + i] // 32                  # struct start (offsets relative to the array body)
            k = s + w[s + 2] // 32                          # signers, relative to the struct start
            m = w[k]
            if m > 256:
                return None
            out.append({"source_chain_selector": str(w[s]), "threshold": w[s + 1],
                        "signers": ["0x" + x[24:] for x in hexw[k + 1:k + 1 + m]]})
        return out
    except IndexError:
        return None


def _inbound_implementations(ret: str | None) -> list[str] | None:
    """Decode VersionedVerifierResolver.getAllInboundImplementations(): (bytes4 version, address verifier)[]."""
    if not ret or len(ret) < 2 + 64 * 2:
        return None
    hexw = [ret[2 + i:2 + i + 64] for i in range(0, len(ret) - 2, 64)]
    try:
        a = int(hexw[0], 16) // 32
        n = int(hexw[a], 16)
        if n > 64:
            return None
        return ["0x" + hexw[a + 1 + 2 * i + 1][24:] for i in range(n)]
    except (ValueError, IndexError):
        return None


def _read_ccip_committee(rpc: Rpc, to: str, block: str) -> dict:
    """The address Chainlink lists may be a VersionedVerifierResolver that points to the committee
    verifier per message version; follow it to every inbound implementation and read those."""
    cfgs = _signature_configs(_call(rpc, to, selector("getAllSignatureConfigs()"), block))
    implementations: list[str] = []
    if not cfgs:
        implementations = _inbound_implementations(
            _call(rpc, to, selector("getAllInboundImplementations()"), block)) or []
        cfgs = []
        for impl in implementations:
            cfgs += _signature_configs(_call(rpc, impl, selector("getAllSignatureConfigs()"), block)) or []
    if not cfgs:
        return {"contract": to, "implementations": implementations, "source_chains": None,
                "signature_threshold": None, "signers": None}
    thresholds = sorted({c["threshold"] for c in cfgs})
    sizes = sorted({len(c["signers"]) for c in cfgs})
    return {
        "contract": to,
        "implementations": implementations,
        "source_chains": len({c["source_chain_selector"] for c in cfgs}),
        "signature_threshold": thresholds[0] if len(thresholds) == 1 else None,
        "threshold_range": [thresholds[0], thresholds[-1]],
        "signers": sizes[0] if len(sizes) == 1 else None,
        "signers_range": [sizes[0], sizes[-1]],
        "distinct_signers": len({s for c in cfgs for s in c["signers"]}),
    }


def _uln_config(ret: str | None) -> dict | None:
    """Decode EndpointV2.getConfig(..., CONFIG_TYPE_ULN): bytes holding abi.encode(UlnConfig), where
    UlnConfig = (uint64 confirmations, uint8 requiredDVNCount, uint8 optionalDVNCount,
    uint8 optionalDVNThreshold, address[] requiredDVNs, address[] optionalDVNs)."""
    if not ret or len(ret) < 2 + 64 * 4:
        return None
    hexw = [ret[2 + i:2 + i + 64] for i in range(0, len(ret) - 2, 64)]
    try:
        d = int(hexw[0], 16) // 32 + 1              # first word of the bytes payload
        t = d + int(hexw[d], 16) // 32              # the tuple (dynamic, so behind an offset)
        conf, req_n, opt_n, opt_t = (int(hexw[t + i], 16) for i in range(4))

        def arr(rel: int) -> list[str]:
            k = t + rel // 32
            n = int(hexw[k], 16)
            if n > 64:
                raise ValueError("too many DVNs")
            return ["0x" + w[24:] for w in hexw[k + 1:k + 1 + n]]
        req, opt = arr(int(hexw[t + 4], 16)), arr(int(hexw[t + 5], 16))
    except (ValueError, IndexError):
        return None
    if len(req) != req_n or len(opt) != opt_n:
        return None
    return {"confirmations": conf, "required_dvns": req, "optional_dvns": opt, "optional_threshold": opt_t}


def _read_layerzero_app(rpc: Rpc, endpoint: str, app: dict, block: str) -> dict:
    oapp, eid = app["oapp"], int(app["eid"])
    pad = lambda a: "0" * 24 + a[2:].lower()
    out = {"symbol": app.get("symbol"), "oapp": oapp, "eid": eid, "route": app.get("route"),
           "receive_library": None, "default_library": None, "confirmations": None,
           "required_dvns": None, "optional_dvns": None, "optional_threshold": None}
    ret = _call(rpc, endpoint, selector("getReceiveLibrary(address,uint32)") + pad(oapp) + eid.to_bytes(32, "big").hex(), block)
    lib = _addr_from_word("0x" + ret[2:66]) if ret and len(ret) >= 130 else None
    if not lib:
        return out
    out["receive_library"], out["default_library"] = lib, int(ret[66:130], 16) == 1
    cfg = _uln_config(_call(rpc, endpoint, selector("getConfig(address,address,uint32,uint32)") + pad(oapp) + pad(lib)
                            + eid.to_bytes(32, "big").hex() + (2).to_bytes(32, "big").hex(), block))
    if cfg:
        out.update(cfg)
    return out


def _read_wormhole(rpc: Rpc, to: str, block: str) -> dict:
    index = _uint(_call(rpc, to, selector("getCurrentGuardianSetIndex()"), block))
    keys = None
    if index is not None:
        keys = _guardian_keys(_call(rpc, to, selector("getGuardianSet(uint32)") + index.to_bytes(32, "big").hex(), block))
    n = len(keys) if keys is not None else None
    return {
        "contract": to,
        "guardian_set_index": index,
        "guardians": n,
        "signature_threshold": (n * 2) // 3 + 1 if n else None,
        "guardian_keys": keys,
    }


def _holder_from_dict(d: dict) -> Holder:
    return Holder(d["address"], d["kind"], d.get("revealed"), d.get("threshold"),
                  [_holder_from_dict(o) for o in d.get("owners") or []], d.get("delay_seconds"),
                  _holder_from_dict(d["controller"]) if d.get("controller") else None, d.get("label", ""),
                  [_holder_from_dict(o) for o in d.get("proposers") or []],
                  [_holder_from_dict(o) for o in d.get("executors") or []],
                  [_holder_from_dict(o) for o in d.get("cancellers") or []],
                  list(d.get("weights") or []))


def render_markdown_section(snap: dict | None, symbol: str) -> str:
    """'Who holds the keys' section for a token report; empty when there is no snapshot for it."""
    if not snap or symbol not in snap.get("tokens", {}):
        return ""
    t = snap["tokens"][symbol]
    chain = snap.get("chain", "ethereum")
    where = f"slot {snap['slot']:,}" if "slot" in snap else f"block {snap['block']:,}"
    name = CHAIN_NAMES.get(chain, chain)
    lines = ["", f"## Who holds the keys on {name}", "",
             f"Read from {name} at {where} ({snap['read_at']}), {'mint' if chain == 'solana' else 'token'} `{t['token']}`.", ""]
    if t.get("error"):
        return "\n".join(lines + [f"Not read: {t['error']}.", ""]) + "\n"
    if t.get("note"):
        lines += [f"Note: {t['note']}.", ""]
    if not t["roles"]:
        return "\n".join(lines + ["No role getter or proxy-admin slot returned an address "
                                  "(roles may be held through a role registry this reader does not enumerate).", ""]) + "\n"
    lines += ["| Role | Holder | What controls it |", "|---|---|---|"]
    for role, h in t["roles"].items():
        lines.append(f"| {role} | `{h['address']}` | {_holder_from_dict(h).summary()} |")
    from pqcouncil.control import render_markdown

    lines += [""] + render_markdown(t, chain) + [NOTE, ""]
    return "\n".join(lines) + "\n"
