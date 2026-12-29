from pqcouncil.keccak import keccak256, selector
from pqcouncil.onchain import ADMIN_SLOTS, Holder, RpcError, read_token, render_markdown_section


def test_keccak_vectors():
    assert keccak256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
    assert selector("transfer(address,uint256)") == "0xa9059cbb"
    assert ADMIN_SLOTS["proxy admin (EIP-1967)"] == "0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103"


TOKEN = "0x" + "11" * 20
SAFE = "0x" + "22" * 20
EOA1 = "0x" + "33" * 20
EOA2 = "0x" + "44" * 20
ADMIN = "0x" + "55" * 20


def word(addr: str) -> str:
    return "0x" + "0" * 24 + addr[2:]


def abi_string(s: str) -> str:
    b = s.encode()
    return "0x" + (32).to_bytes(32, "big").hex() + len(b).to_bytes(32, "big").hex() + b.ljust(32, b"\0").hex()


class FakeRpc:
    def __init__(self, symbol="USDT"):
        self.symbol = symbol

    def call(self, method, params):
        from pqcouncil.onchain import RpcError

        if method == "eth_call":
            to, data = params[0]["to"], params[0]["data"]
            table = {
                (TOKEN, selector("symbol()")): abi_string(self.symbol),
                (TOKEN, selector("owner()")): word(SAFE),
                (TOKEN, selector("pauser()")): word(EOA2),
                (SAFE, selector("getThreshold()")): "0x" + (2).to_bytes(32, "big").hex(),
                (SAFE, selector("getOwners()")): "0x" + (32).to_bytes(32, "big").hex() + (2).to_bytes(32, "big").hex()
                + word(EOA1)[2:] + word(EOA2)[2:],
                (ADMIN, selector("getMinDelay()")): "0x" + (172800).to_bytes(32, "big").hex(),
            }
            if (to, data) in table:
                return table[(to, data)]
            raise RpcError("execution reverted")
        if method == "eth_getStorageAt":
            return word(ADMIN) if params[1] == ADMIN_SLOTS["proxy admin (EIP-1967)"] else "0x" + "0" * 64
        if method == "eth_getCode":
            return "0x6080" if params[0] in (SAFE, ADMIN) else "0x"
        if method == "eth_getTransactionCount":
            return "0x5" if params[0] == EOA1 else "0x0"
        raise AssertionError(method)


def test_read_token_classifies_holders():
    tk = read_token(FakeRpc(), {"symbol": "USDT", "address": TOKEN}, "0x10")
    assert tk.error == ""
    assert set(tk.roles) == {"owner", "pauser", "proxy admin (EIP-1967)"}
    owner = tk.roles["owner"]
    assert owner.kind == "safe" and owner.threshold == 2
    assert [o.revealed for o in owner.owners] == [True, False]
    assert tk.roles["pauser"].kind == "eoa" and tk.roles["pauser"].revealed is False
    assert tk.roles["proxy admin (EIP-1967)"].kind == "timelock"
    assert "2 d" in tk.roles["proxy admin (EIP-1967)"].summary()


def test_wrong_symbol_is_not_trusted():
    tk = read_token(FakeRpc(symbol="FAKE"), {"symbol": "USDT", "address": TOKEN}, "0x10")
    assert tk.error and not tk.roles


def test_markdown_section():
    from dataclasses import asdict

    tk = read_token(FakeRpc(), {"symbol": "USDT", "address": TOKEN}, "0x10")
    snap = {"block": 16, "read_at": "2026-12-04", "tokens": {"USDT": asdict(tk)}}
    md = render_markdown_section(snap, "USDT")
    assert "## Who holds the keys on Ethereum" in md and "Safe multisig, 2 of 2" in md
    assert "### What it takes to use each power" in md and "| Pause all transfers | pauser | 1 key | none |" in md
    assert render_markdown_section(snap, "USDC") == "" and render_markdown_section(None, "USDT") == ""
    assert Holder(EOA1, "eoa", revealed=True).summary().startswith("single key")


def test_site_shows_key_holders():
    from dataclasses import asdict

    from pqcouncil.site.build import _key_holders_html

    tk = read_token(FakeRpc(), {"symbol": "USDT", "address": TOKEN}, "0x10")
    ctx = {"key_holders": {"block": 16, "read_at": "2026-12-04", "tokens": {"USDT": asdict(tk)}}}
    html = _key_holders_html("USDT", ctx)
    assert "Who holds the keys on Ethereum" in html and "timelock (delay 2 d)" in html
    assert "What it takes to control the token on Ethereum" in html and "Pause all transfers" in html
    assert _key_holders_html("USDC", ctx) == ""


def _fake_logs(rpc, address, topics, start, end):
    from pqcouncil.onchain import RELY, RELY_NOTE, ROLE_GRANTED

    t0 = topics[0]
    minter = "0x" + keccak256(b"MINTER_ROLE").hex()
    if t0 == ROLE_GRANTED:
        return [{"topics": [t0, minter, "0x" + "0" * 24 + EOA1[2:], "0x"]},
                {"topics": [t0, minter, "0x" + "0" * 24 + EOA2[2:], "0x"]}]
    if t0 == RELY:
        return [{"topics": [t0, "0x" + "0" * 24 + EOA1[2:]]}]
    if t0 == RELY_NOTE:
        return [{"topics": [t0, "0x" + "0" * 64, "0x" + "0" * 24 + EOA2[2:]]}]
    return []


class LogRpc(FakeRpc):
    """Adds hasRole / wards answers (logs come from _fake_logs)."""

    def call(self, method, params):
        if method == "eth_call":
            data = params[0]["data"]
            if data.startswith(selector("hasRole(bytes32,address)")):
                return "0x" + (1 if data.endswith(EOA1[2:]) else 0).to_bytes(32, "big").hex()
            if data.startswith(selector("wards(address)")):
                return "0x" + (1).to_bytes(32, "big").hex()
        return super().call(method, params)


def test_role_and_ward_members_from_logs(monkeypatch):
    import pqcouncil.onchain as oc

    monkeypatch.setattr(oc, "_logs", _fake_logs)
    rpc = LogRpc()
    assert oc.role_members(rpc, TOKEN, 0, hex(3_000_000)) == {"MINTER_ROLE": [EOA1]}  # EOA2 was revoked
    assert oc.ward_members(rpc, TOKEN, 0, hex(3_000_000)) == sorted([EOA1, EOA2])
    tk = read_token(rpc, {"symbol": "USDT", "address": TOKEN, "registry": "accesscontrol", "from_block": 1}, hex(3_000_000))
    assert tk.roles["MINTER_ROLE"].kind == "eoa"


def test_without_log_source_getters_still_count(monkeypatch):
    monkeypatch.delenv("ETHERSCAN_API_KEY", raising=False)
    tk = read_token(FakeRpc(), {"symbol": "USDT", "address": TOKEN, "registry": "wards", "from_block": 1}, "0x10")
    assert "owner" in tk.roles and "ETHERSCAN_API_KEY" in tk.note


def test_solana_mint_authorities():
    from pqcouncil.onchain_solana import b58encode, classify, read_mint

    key = b58encode(bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"))
    pda = "5x38Kp4hvdomTCnCrAny4UtMUt5rQBdB6px2K1Ui45Wq"  # USDC's Metaplex metadata PDA (off-curve)

    class SolRpc:
        def call(self, method, params):
            assert method == "getAccountInfo"
            if params[0] == "MINT":
                return {"value": {"owner": "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb", "data": {"parsed": {
                    "type": "mint", "info": {"mintAuthority": key, "freezeAuthority": pda, "extensions": [
                        {"extension": "tokenMetadata", "state": {"symbol": "PYUSD", "updateAuthority": key}},
                        {"extension": "permanentDelegate", "state": {"delegate": pda}}]}}}}}
            return {"value": {"owner": "SQDS4ep65T869zMMBKyuUq6SqBnvbBXCLVHNLpopbiTnN", "data": ["", "base64"]}}

    tk = read_mint(SolRpc(), {"symbol": "PYUSD", "mint": "MINT"})
    assert tk.error == ""
    assert tk.roles["mint authority"].kind == "solana-key"
    assert tk.roles["freeze authority"].kind == "pda" and "Squads v4" in tk.roles["freeze authority"].summary()
    assert "permanentDelegate delegate" in tk.roles and "tokenMetadata updateAuthority" in tk.roles
    assert read_mint(SolRpc(), {"symbol": "USDC", "mint": "MINT"}).error
    assert classify(SolRpc(), key).summary().startswith("single key (Ed25519")


def test_tron_addresses():
    from pqcouncil.onchain_tron import to_base58, to_hex

    assert to_hex("TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t") == "0xa614f803b6fd780986a42c78ec9c7f77e6ded13c"
    assert to_base58("0xa614f803b6fd780986a42c78ec9c7f77e6ded13c") == "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"
    import pytest
    with pytest.raises(ValueError):
        to_hex("TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6u")


def test_paxos_role_names_resolve():
    from pqcouncil.onchain import _ROLE_BY_ID

    names = set(_ROLE_BY_ID.values())
    for n in ("MULT_ADMIN_ROLE", "MULT_RATE_ROLE", "PAYOUT_GROUP_ADMIN_ROLE", "PAYOUT_GROUP_REGISTRAR_ROLE",
              "CLAIM_ADMIN_ROLE", "CLAIM_OPERATOR_ROLE", "SUPPLY_CONTROLLER_ROLE"):
        assert n in names
    assert _ROLE_BY_ID["0x" + keccak256(b"MULT_ADMIN_ROLE").hex()].startswith("MULT_ADMIN")
    assert keccak256(b"CLAIM_ADMIN_ROLE").hex().startswith("b552f1be")  # seen on-chain on USDG


MS = "0x" + "77" * 20


class MultiSignRpc(FakeRpc):
    """Ripple MultiSign at MS: quorum 2, signers EOA1 (weight 1) and EOA2 (weight 2)."""

    def call(self, method, params):
        if method == "eth_call" and params[0]["to"] == MS:
            data = params[0]["data"]
            if data == selector("quorum()"):
                return "0x" + (2).to_bytes(32, "big").hex()
            if data == selector("signers()"):
                return "0x" + (32).to_bytes(32, "big").hex() + (2).to_bytes(32, "big").hex() + word(EOA1)[2:] + word(EOA2)[2:]
            if data.startswith(selector("signerWeight(address)")):
                return "0x" + (1 if data.endswith(EOA1[2:]) else 2).to_bytes(32, "big").hex()
        if method == "eth_getCode" and params[0] == MS:
            return "0x6080"
        return super().call(method, params)


def test_ripple_multisign():
    from pqcouncil.onchain import classify

    h = classify(MultiSignRpc(), MS, "0x10")
    assert h.kind == "safe" and h.threshold == 2 and h.weights == [1, 2]
    assert h.owners[0].revealed is True and h.owners[1].revealed is None  # off-chain signer, nonce 0
    assert "quorum 2 of total weight 3 across 2 signers" in h.summary()
    from dataclasses import asdict

    from pqcouncil.onchain import _holder_from_dict
    assert _holder_from_dict(asdict(h)).summary() == h.summary()


def test_timelock_groups(monkeypatch):
    import pqcouncil.onchain as oc

    members = {"PROPOSER_ROLE": [EOA1], "EXECUTOR_ROLE": [oc.ZERO], "CANCELLER_ROLE": [EOA1]}
    monkeypatch.setattr(oc, "enumerable_members", lambda rpc, a, b: {})
    monkeypatch.setattr(oc, "role_members", lambda rpc, a, s, b: members if a == ADMIN else {})
    nested = oc.Holder("0x" + "99" * 20, "contract", controller=oc.Holder(ADMIN, "timelock", delay_seconds=86400))
    oc.fill_timelocks(FakeRpc(), [nested], 1, "0x10")
    tl = nested.controller
    assert [p.address for p in tl.proposers] == [EOA1] and tl.executors[0].kind == "anyone"
    s = tl.summary()
    assert "proposers: single key" in s and "executors: anyone" in s and "cancellers: single key" in s


def test_tron_sent_transaction():
    from pqcouncil.onchain_tron import sent_transaction

    assert sent_transaction({"latest_consume_free_time": 1700000000000})
    assert sent_transaction({"account_resource": {"latest_consume_time_for_energy": 1}})
    assert not sent_transaction({"balance": 5, "create_time": 1})


def test_deep_multisig_owners_are_not_called_contracts():
    h = Holder("0x" + "77" * 20, "safe", threshold=7, owners=[Holder("0x" + "01" * 20, "unknown")] * 11, weights=[2] * 11)
    h.label = "Ripple MultiSign (weighted)"
    assert "across 11 signers (not classified this deep)" in h.summary()


def test_read_bridges_reads_the_cctp_attester_threshold_and_manager():
    from pqcouncil.onchain import read_bridges

    class BridgeRpc(FakeRpc):
        def call(self, method, params):
            if method == "eth_call" and params[0]["to"] == TOKEN:
                data = params[0]["data"]
                if data == selector("signatureThreshold()"):
                    return "0x" + (2).to_bytes(32, "big").hex()
                if data == selector("getNumEnabledAttesters()"):
                    return "0x" + (3).to_bytes(32, "big").hex()
                if data == selector("attesterManager()"):
                    return word(SAFE)
            return super().call(method, params)

    entries = [{"id": "cctp", "onchain": {"chain": "ethereum", "contract": TOKEN, "reader": "cctp-attestable"}},
               {"id": "other", "onchain": {"chain": "bnb", "contract": TOKEN, "reader": "cctp-attestable"}},
               {"id": "none"}]
    out = read_bridges(BridgeRpc(), "0x10", "ethereum", entries)
    assert set(out) == {"cctp"}
    assert out["cctp"]["signature_threshold"] == 2 and out["cctp"]["enabled_attesters"] == 3
    assert out["cctp"]["attester_manager"]["kind"] == "safe"


def test_bridges_page_shows_the_on_chain_reading_and_asset_pages_link_their_bridge():
    from pqcouncil.site.build import _bridge_onchain, _bridges_for

    snap = {"chain": "ethereum", "block": 123, "read_at": "2026-12-27", "tokens": {},
            "bridges": {"cctp": {"contract": "0x81D40F21F12A8F0E3252Bccb954D722d4c464B64", "signature_threshold": 2,
                                 "enabled_attesters": 3, "attester_manager": {"address": EOA1, "kind": "eoa"}}}}
    html = _bridge_onchain("cctp", {"key_holders": [snap]})
    assert "<strong>2 of 3</strong> enabled attesters must sign" in html and "block 123" in html
    assert _bridge_onchain("cctp", {"key_holders": []}) == ""
    assert [b["id"] for b in _bridges_for("USDC", {})] == ["cctp"]
    assert [b["id"] for b in _bridges_for("PYUSD", {})] == ["layerzero"]
    assert _bridges_for("BTC", {}) == []


def test_read_bridges_reads_the_wormhole_guardian_set_and_quorum():
    from pqcouncil.onchain import _guardian_keys, read_bridges

    keys = ["0x" + f"{i:040x}" for i in range(1, 20)]
    ret = "0x" + "".join(x.to_bytes(32, "big").hex() for x in (32, 64, 0, len(keys))) + "".join("0" * 24 + k[2:] for k in keys)
    assert _guardian_keys(ret) == keys and _guardian_keys("0x") is None

    class WormholeRpc(FakeRpc):
        def call(self, method, params):
            if method == "eth_call" and params[0]["to"] == TOKEN:
                data = params[0]["data"]
                if data == selector("getCurrentGuardianSetIndex()"):
                    return "0x" + (4).to_bytes(32, "big").hex()
                if data == selector("getGuardianSet(uint32)") + (4).to_bytes(32, "big").hex():
                    return ret
            return super().call(method, params)

    out = read_bridges(WormholeRpc(), "0x10", "ethereum",
                       [{"id": "wormhole", "onchain": {"chain": "ethereum", "contract": TOKEN, "reader": "wormhole-core"}}])
    w = out["wormhole"]
    assert (w["guardian_set_index"], w["guardians"], w["signature_threshold"]) == (4, 19, 13)


def test_bridges_page_shows_the_wormhole_reading():
    from pqcouncil.site.build import _bridge_onchain

    snap = {"chain": "ethereum", "block": 9, "read_at": "2026-12-27", "tokens": {},
            "bridges": {"wormhole": {"contract": "0x98f3c9e6E3fAce36bAAd05FE09d375Ef1464288B", "guardian_set_index": 4,
                                     "guardians": 19, "signature_threshold": 13, "guardian_keys": []}}}
    assert "<strong>13 of 19</strong> guardians in set 4 must sign" in _bridge_onchain("wormhole", {"key_holders": [snap]})


def _encode_signature_configs(cfgs):
    w = lambda x: x.to_bytes(32, "big").hex()
    structs = [w(sel) + w(thr) + w(96) + w(len(signers)) + "".join("0" * 24 + s[2:] for s in signers)
               for sel, thr, signers in cfgs]
    offsets, pos = [], 32 * len(structs)
    for s in structs:
        offsets.append(pos)
        pos += len(s) // 2
    return "0x" + w(32) + w(len(structs)) + "".join(w(o) for o in offsets) + "".join(structs)


def test_read_bridges_reads_ccip_committee_signature_configs():
    from pqcouncil.onchain import _signature_configs, read_bridges

    signers = ["0x" + f"{i:040x}" for i in range(1, 17)]
    ret = _encode_signature_configs([(4949039107694359620, 6, signers), (5009297550715157269, 6, signers[:16])])
    cfgs = _signature_configs(ret)
    assert len(cfgs) == 2 and cfgs[0]["threshold"] == 6 and cfgs[0]["signers"] == signers
    assert cfgs[0]["source_chain_selector"] == "4949039107694359620"
    assert _signature_configs("0x") is None

    class CcipRpc(FakeRpc):
        def call(self, method, params):
            if method == "eth_call" and params[0]["to"] == TOKEN and params[0]["data"] == selector("getAllSignatureConfigs()"):
                return ret
            return super().call(method, params)

    out = read_bridges(CcipRpc(), "0x10", "ethereum",
                       [{"id": "ccip", "onchain": {"chain": "ethereum", "contract": TOKEN, "reader": "ccip-committee"}}])["ccip"]
    assert (out["source_chains"], out["signature_threshold"], out["signers"], out["distinct_signers"]) == (2, 6, 16, 16)


def test_bridges_page_shows_the_ccip_committee_reading():
    from pqcouncil.site.build import _bridge_onchain

    snap = {"chain": "ethereum", "block": 7, "read_at": "2026-12-27", "tokens": {},
            "bridges": {"ccip": {"contract": "0x2CaAfd3B4Cf606220580c885Bd2B448FB93dC03b", "source_chains": 40,
                                 "signature_threshold": None, "threshold_range": [5, 6], "signers": 16,
                                 "signers_range": [16, 16], "distinct_signers": 16}}}
    html = _bridge_onchain("ccip", {"key_holders": [snap]})
    assert "<strong>5–6 of 16</strong> committee signers must sign" in html and "40 source chains" in html
    empty = {"chain": "ethereum", "bridges": {"ccip": {"contract": "0x2C", "source_chains": None}}}
    assert _bridge_onchain("ccip", {"key_holders": [empty]}) == ""


def test_ccip_reader_follows_the_versioned_verifier_resolver():
    from pqcouncil.onchain import _inbound_implementations, read_bridges

    impl = "0x" + "ab" * 20
    w = lambda x: x.to_bytes(32, "big").hex()
    resolver_ret = "0x" + w(32) + w(1) + ("49ff34ed" + "0" * 56) + ("0" * 24 + impl[2:])
    assert _inbound_implementations(resolver_ret) == [impl] and _inbound_implementations("0x") is None
    signers = ["0x" + f"{i:040x}" for i in range(1, 17)]
    cfg_ret = _encode_signature_configs([(1, 6, signers), (2, 6, signers)])

    class ResolverRpc(FakeRpc):
        def call(self, method, params):
            if method == "eth_call":
                to, data = params[0]["to"], params[0]["data"]
                if to == TOKEN and data == selector("getAllSignatureConfigs()"):
                    raise RpcError("execution reverted")
                if to == TOKEN and data == selector("getAllInboundImplementations()"):
                    return resolver_ret
                if to == impl and data == selector("getAllSignatureConfigs()"):
                    return cfg_ret
            return super().call(method, params)

    out = read_bridges(ResolverRpc(), "0x10", "ethereum",
                       [{"id": "ccip", "onchain": {"chain": "ethereum", "contract": TOKEN, "reader": "ccip-committee"}}])["ccip"]
    assert out["implementations"] == [impl]
    assert (out["source_chains"], out["signature_threshold"], out["signers"]) == (2, 6, 16)


def test_layerzero_reader_decodes_the_uln_config_of_an_app():
    from pqcouncil.onchain import _uln_config, read_bridges
    from pqcouncil.site.build import _bridge_onchain

    w = lambda x: x.to_bytes(32, "big").hex()
    a = lambda s: "0" * 24 + s[2:]
    lib, oapp, endpoint = "0x" + "11" * 20, "0x" + "22" * 20, "0x" + "33" * 20
    req = ["0x" + "a1" * 20, "0x" + "a2" * 20]
    opt = ["0x" + "b1" * 20, "0x" + "b2" * 20, "0x" + "b3" * 20]
    # UlnConfig tuple: 6 head words, then required array (len + 2), then optional array (len + 3).
    tup = (w(15) + w(2) + w(3) + w(2) + w(6 * 32) + w((6 + 3) * 32)
           + w(2) + "".join(a(x) for x in req) + w(3) + "".join(a(x) for x in opt))
    payload = w(32) + tup
    cfg_ret = "0x" + w(32) + w(len(payload) // 2) + payload
    got = _uln_config(cfg_ret)
    assert got == {"confirmations": 15, "required_dvns": req, "optional_dvns": opt, "optional_threshold": 2}
    assert _uln_config("0x") is None

    class LzRpc(FakeRpc):
        def call(self, method, params):
            if method == "eth_call" and params[0]["to"] == endpoint:
                data = params[0]["data"]
                if data.startswith(selector("getReceiveLibrary(address,uint32)")):
                    return "0x" + a(lib) + w(1)
                if data.startswith(selector("getConfig(address,address,uint32,uint32)")):
                    assert data.endswith(w(30110) + w(2))
                    return cfg_ret
            return super().call(method, params)

    entry = {"id": "layerzero", "onchain": {"chain": "ethereum", "contract": endpoint, "reader": "layerzero-oft",
             "apps": [{"symbol": "USDT", "oapp": oapp, "eid": 30110, "route": "USDT0, Arbitrum to Ethereum"}]}}
    out = read_bridges(LzRpc(), "0x10", "ethereum", [entry])["layerzero"]
    app = out["apps"][0]
    assert (app["receive_library"], app["default_library"], app["confirmations"]) == (lib, True, 15)
    assert app["required_dvns"] == req and app["optional_threshold"] == 2
    line = _bridge_onchain("layerzero", {"key_holders": [{"chain": "ethereum", "block": "0x10", "bridges": {"layerzero": out}}]})
    assert "USDT0, Arbitrum to Ethereum: <strong>2 required DVNs plus 2 of 3 optional</strong> must attest" in line
