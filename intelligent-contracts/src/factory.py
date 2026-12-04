# ---------------------------------------------------------------------------
# IntelligentOracleFactory: oracle templates by kind + registry
#
# The factory stores one oracle source per kind ("web", "tweet_proxy", ...). The factory
# owner can add a kind or replace a kind's source without redeploying the factory; an
# oracle that is already deployed never changes. create_oracle(kind, params) deploys the
# kind's source with params as constructor keyword arguments and the caller as owner,
# on="finalized", and records the predicted address in the registry.
# ---------------------------------------------------------------------------

_KIND_NAME_RE = r"^[a-z][a-z0-9_]{0,31}$"
_RESERVED_PARAMS = ("owner",)


class IntelligentOracleFactory(gl.contract.Contract):
    owner: Address
    kind_codes: TreeMap[str, str]
    kind_names: DynArray[str]
    contract_addresses: DynArray[str]
    oracle_kinds: DynArray[str]
    oracle_owners: DynArray[str]
    oracle_market_ids: DynArray[str]

    def __init__(self, kinds: dict[str, str] = {}):
        # Kinds may also be added later with add_kind. A Bradbury transaction is capped at
        # 32M gas (about 40 KB of payload), so a deploy script adds them one per transaction.
        _require(isinstance(kinds, dict), "kinds must be a dict of kind name to source.")
        self.owner = gl.message.sender_address
        for kind in sorted(kinds.keys()):
            self._store_kind(kind, kinds[kind])

    def _store_kind(self, kind: str, code: str) -> None:
        name = str(kind or "")
        _require(re.match(_KIND_NAME_RE, name), "Invalid kind name.")
        source = str(code or "")
        _require('"Depends"' in source[:2000], "Kind code must start with a pinned runner header.")
        _require("class IntelligentOracle(" in source, "Kind code must define IntelligentOracle.")
        if self.kind_codes.get(name) is None:
            self.kind_names.append(name)
        self.kind_codes[name] = source

    def _only_owner(self) -> None:
        if gl.message.sender_address != self.owner:
            _fail(ERROR_EXPECTED, "unauthorized")

    # ---- kinds (factory owner) ------------------------------------------------------

    @gl.public.write
    def add_kind(self, kind: str, code: str) -> None:
        self._only_owner()
        _require(self.kind_codes.get(str(kind or "")) is None, "Kind already exists.")
        self._store_kind(kind, code)

    @gl.public.write
    def set_kind(self, kind: str, code: str) -> None:
        """Replace a kind's source. Affects only oracles created afterwards."""
        self._only_owner()
        _require(self.kind_codes.get(str(kind or "")) is not None, "Unknown kind.")
        self._store_kind(kind, code)

    @gl.public.write
    def transfer_ownership(self, new_owner: str) -> None:
        self._only_owner()
        try:
            self.owner = _as_address(new_owner)
        except Exception:
            _fail(ERROR_EXPECTED, "new_owner must be an address.")

    # ---- create -----------------------------------------------------------------------

    @gl.public.write
    def create_oracle(self, kind: str, params: dict) -> str:
        """Deploy an oracle of ``kind``. ``params`` are the kind's constructor keyword
        arguments (see CONTRACT_API.md). The caller becomes the oracle owner. Returns the
        oracle address; the deploy itself runs once this transaction is finalized."""
        code = self.kind_codes.get(str(kind or ""))
        _require(code is not None, "Unknown kind.")
        _require(isinstance(params, dict), "params must be a dict.")
        for key in _RESERVED_PARAMS:
            _require(key not in params, f"params must not set {key}; the caller is the owner.")
        _validate_common_params(params)

        kwargs = dict(params)
        caller = gl.message.sender_address
        kwargs["owner"] = caller
        return self._deploy(str(kind), code, kwargs, caller, str(params.get("prediction_market_id") or ""))

    @gl.public.write
    def create_new_prediction_market(
        self,
        prediction_market_id: str,
        title: str,
        description: str,
        potential_outcomes: list[str],
        rules: list[str],
        data_source_domains: list[str],
        resolution_urls: list[str],
        earliest_resolution_date: str,
    ) -> str:
        """v1-compatible entry point: a "web" oracle that anyone may resolve, as in v1."""
        params = {
            "prediction_market_id": prediction_market_id,
            "title": title,
            "description": description,
            "potential_outcomes": potential_outcomes,
            "rules": rules,
            "data_source_domains": data_source_domains,
            "resolution_urls": resolution_urls,
            "resolution_date": earliest_resolution_date,
            "resolve_policy": POLICY_ANYONE,
        }
        return self.create_oracle("web", params)

    def _deploy(self, kind: str, code: str, kwargs: dict, caller, market_id: str) -> str:
        salt = len(self.contract_addresses) + 1
        address = gl.contract.deploy(
            code=code.encode("utf-8"),
            kwargs=kwargs,
            salted=gl.contract.Salted(salt),
            on="finalized",
        )
        address_hex = address.as_hex
        self.contract_addresses.append(address_hex)
        self.oracle_kinds.append(kind)
        self.oracle_owners.append(caller.as_hex)
        self.oracle_market_ids.append(market_id)
        return address_hex

    # ---- views --------------------------------------------------------------------------

    @gl.public.view
    def get_owner(self) -> str:
        return self.owner.as_hex

    @gl.public.view
    def get_kinds(self) -> list[str]:
        return list(self.kind_names)

    @gl.public.view
    def get_kind_code(self, kind: str) -> str:
        code = self.kind_codes.get(str(kind or ""))
        _require(code is not None, "Unknown kind.")
        return code

    @gl.public.view
    def get_contract_addresses(self) -> list[str]:
        return list(self.contract_addresses)

    @gl.public.view
    def get_oracle_count(self) -> int:
        return len(self.contract_addresses)

    @gl.public.view
    def get_oracle(self, index: int) -> dict:
        _require(0 <= index < len(self.contract_addresses), "oracle index out of range.")
        return {
            "address": self.contract_addresses[index],
            "kind": self.oracle_kinds[index],
            "owner": self.oracle_owners[index],
            "prediction_market_id": self.oracle_market_ids[index],
        }
