"""Zero-cost eligibility and conservative concurrent fixture quota ledger (R06/R07).
No network client, billing SDK or paid fallback. Provider verification and
durable transactional ledger remain native P1/P2 work.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from threading import RLock
import re
from physics_autopilot.core.contracts import require, ident, integer, boolean

def _route_key(key):
    require(type(key) is tuple and len(key) == 4, "exact route tuple required")
    provider, account, model, capability = key
    for v in (provider, account, capability):
        ident(v)
    # Model IDs are not file paths or URLs. A provider/model alias may contain "/".
    require(type(model) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}", model)
            is not None and "://" not in model and ".." not in model.split("/"),
            "invalid model identifier")

@dataclass(frozen=True, slots=True)
class Route:
    provider: str
    account: str
    model: str
    capability: str
    valid_until: int
    price_microdollars: int | None
    free_verified: bool
    commercial_use: bool
    billing_verified: bool
    account_quota: int

    def __post_init__(self):
        _route_key(self.key)
        integer(1)(self.valid_until)
        if self.price_microdollars is not None:
            integer()(self.price_microdollars)
        for value in (self.free_verified, self.commercial_use, self.billing_verified):
            boolean(value)
        integer(0, 1_000_000)(self.account_quota)

    @property
    def key(self):
        return self.provider, self.account, self.model, self.capability

    @property
    def group(self):
        return self.provider, self.account

    def eligible(self, now):
        integer()(now)
        return (now < self.valid_until and self.price_microdollars == 0
                and self.free_verified and self.commercial_use and self.billing_verified)

@dataclass(frozen=True, slots=True)
class Reservation:
    request_id: str
    route_key: tuple
    group: tuple
    units: int
    status: str = "RESERVED"

class FixtureQuotaLedger:
    def __init__(self, routes, total_quota):
        integer(0, 1_000_000)(total_quota)
        self._total_quota = total_quota
        self._routes = {}
        self._groups = {}
        self._entries = {}
        self._lock = RLock()
        for route in routes:
            require(type(route) is Route and route.key not in self._routes,
                    "invalid or duplicate route")
            old = self._groups.setdefault(route.group, route.account_quota)
            require(old == route.account_quota, "conflicting account quota")
            self._routes[route.key] = route

    def reserve(self, request_id, key, now, units=1):
        ident(request_id)
        integer()(now)
        integer(1, 1_000_000)(units)
        _route_key(key)
        with self._lock:
            route = self._routes.get(key)
            require(route is not None and route.eligible(now), "route not verified zero-cost")
            require(request_id not in self._entries, "duplicate or uncertain request")
            total = sum(v.units for v in self._entries.values())
            group_used = sum(v.units for v in self._entries.values() if v.group == route.group)
            require(total + units <= self._total_quota and
                    group_used + units <= self._groups[route.group], "quota exhausted")
            entry = Reservation(request_id, key, route.group, units)
            self._entries[request_id] = entry
            return entry

    def settle(self, request_id, outcome):
        ident(request_id)
        require(type(outcome) is str and outcome in ("SUCCESS", "FAILURE", "UNKNOWN"),
                "invalid outcome")
        with self._lock:
            entry = self._entries.get(request_id)
            require(entry is not None and entry.status == "RESERVED", "reservation not active")
            self._entries[request_id] = replace(entry, status=outcome)
            return self._entries[request_id]

    def snapshot(self):
        with self._lock:
            return tuple(self._entries[k] for k in sorted(self._entries))

    @property
    def used_units(self):
        with self._lock:
            return sum(v.units for v in self._entries.values())

class FixtureGateway:
    """Injected test transport only. The ledger conservatively charges all reservations."""
    def __init__(self, ledger, transport):
        require(type(ledger) is FixtureQuotaLedger and callable(transport), "fixture gateway only")
        self.ledger = ledger
        self._transport = transport

    def call(self, request_id, route_key, now, payload, units=1):
        require(type(payload) is bytes and 0 < len(payload) <= 1_048_576,
                "invalid fixture request")
        self.ledger.reserve(request_id, route_key, now, units)
        try:
            result = self._transport(route_key, payload)
            require(type(result) is bytes and 0 < len(result) <= 1_048_576,
                    "invalid fixture response")
        except Exception:
            self.ledger.settle(request_id, "UNKNOWN")
            raise
        self.ledger.settle(request_id, "SUCCESS")
        return result
