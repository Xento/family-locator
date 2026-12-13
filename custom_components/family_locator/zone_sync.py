"""Plan changes only for regions tracked in the device's HA zone ledger."""
import secrets

from .follow import _number, _valid_position, is_follow


def zone_plan(inventory, desired, ledger):
    if not isinstance(inventory, list) or len(inventory) > 500:
        return None
    by_id = {}
    by_stamp = {}
    for w in inventory:
        if (not isinstance(w, dict) or w.get("_type") != "waypoint"
                or not isinstance(w.get("desc"), str)
                or not isinstance(w.get("rid"), str) or not w["rid"]
                or len(w["rid"]) > 128 or w["rid"] in by_id
                or not _number(w.get("tst"))):
            return None
        by_id[w["rid"]] = w
        by_stamp.setdefault(str(int(w["tst"])), []).append(w)

    def equivalent(old, new):
        return (_valid_position(old) and old["desc"] == new["desc"]
                and old.get("rad") == new["rad"]
                and abs(old["lat"] - new["lat"]) < 1e-6
                and abs(old["lon"] - new["lon"]) < 1e-6)

    changes = []
    used = set(by_id) | set(ledger.values())
    for stamp, new in desired.items():
        rid = ledger.get(stamp)
        old = by_id.get(rid)
        if old is not None and (is_follow(old["desc"]) or old["tst"] != new["tst"]):
            continue
        if not rid or old is None:
            candidates = by_stamp.get(stamp, [])
            if candidates:
                if len(candidates) == 1 and equivalent(candidates[0], new):
                    ledger[stamp] = candidates[0]["rid"]
                continue
            # A private region with the same name must not be duplicated.
            if any(w["desc"] == new["desc"] for w in inventory):
                continue
            if not rid:
                rid = secrets.token_hex(3)
                while rid in used:
                    rid = secrets.token_hex(3)
                ledger[stamp] = rid
                used.add(rid)
        if old is None or not equivalent(old, new):
            changes.append({**new, "rid": rid})
    for stamp in ledger.keys() - desired.keys():
        old = by_id.get(ledger[stamp])
        if old is None:
            del ledger[stamp]
        elif not is_follow(old["desc"]) and str(int(old["tst"])) == stamp:
            changes.append({**old, "lat": 91, "lon": 0, "rad": 0})
    return changes
