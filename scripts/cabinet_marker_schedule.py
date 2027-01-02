# SPDX-License-Identifier: MIT
"""Resolve Cabinet Studio component/terminal labels to auditable marker orders.

This module has no electrical side effects and deliberately never infers a net
from conductor colors, component titles, or unverified proposed connections.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

PROFILE_SITES = {
    "sipun-double-level": ("upper_in", "lower_in", "upper_out", "lower_out"),
    "phoenix-pt4-hesi": ("input", "output", "top"),
}
SITE_TERMINALS = {
    "sipun-double-level": {
        "upper_in": "U.in", "lower_in": "L.in",
        "upper_out": "U.out", "lower_out": "L.out",
    },
    "sipun-signal-double-level": {
        "upper_in": "SIG.in", "lower_in": "0V.in",
        "upper_out": "SIG.out", "lower_out": "0V.out",
    },
    "phoenix-pt4-hesi": {"input": "IN", "output": "OUT", "top": None},
}


def short_text(component_id: str, site: str, family: str) -> str:
    """Create bounded physical legends; full identifiers remain in the manifest.

    These are identification proposals, not electrical potential labels.
    Keep <=4 glyphs on tiny marker faces; actual font/fit is validated in CAD.
    """
    if family == "phoenix-pt4-hesi":
        suffix = {"input": "I", "output": "O", "top": ""}[site]
        value = component_id + suffix
    elif family == "sipun-double-level":
        site_codes = {
            "upper_in": "A", "lower_in": "B",
            "upper_out": "C", "lower_out": "D",
        }
        # The component ID remains visible in the complete manifest.
        # Prefer compact local IDs when the component name is already 4 chars.
        # Reused glyphs are not unique across blocks. Keep full_id as authority.
        value = site_codes[site] if len(component_id) >= 4 else component_id + site_codes[site]
    else:
        raise ValueError("Unknown marker profile")
    if not 1 <= len(value) <= 4:
        raise ValueError(f"Physical legend must contain 1-4 glyphs: {value!r}")
    return value


def resolve(project: dict, *, include_planned: bool = False) -> dict:
    """Create marker inventory from explicit terminal IDs; never rewrite project.

    Family assignments are provisional and explicitly scoped to the known
    cabinet F01-F04 and TB01-TB05/SIG1-SIG6 families; classification of other
    installed fuse blocks, PE-SIG, and future models is deferred.
    """
    if not isinstance(project.get("components"), list):
        raise ValueError("Cabinet Studio 'components' must be an array")
    src = json.dumps(project, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(src.encode("utf-8")).hexdigest()
    assignments = {}
    for n in range(1, 5):
        assignments[f"F{n:02d}"] = "phoenix-pt4-hesi"
    for n in range(1, 6):
        assignments[f"TB{n:02d}"] = "sipun-double-level"
    for n in range(1, 7):
        assignments[f"SIG{n}"] = "sipun-double-level"
    # These are model candidates, not proof of actual SKU compatibility.
    rows = []
    unclassified = []
    seen = set()
    for component in project["components"]:
        cid = component.get("id")
        if not isinstance(cid, str) or not cid or cid in seen:
            raise ValueError(f"Duplicate or invalid component ID: {cid!r}")
        seen.add(cid)
        family = assignments.get(cid)
        if family is None:
            if component.get("kind") in ("fuse", "terminal"):
                unclassified.append(cid)
            continue
        state = component.get("status")
        if state == "removed" or state != "installed" and not include_planned:
            continue
        pins = [p.get("id") for p in component.get("pins", [])]
        if len(pins) != len(set(pins)):
            raise ValueError(f"{cid}: duplicate terminal IDs")
        for site in PROFILE_SITES[family]:
            terminal_map = SITE_TERMINALS["sipun-signal-double-level"] if cid.startswith("SIG") and family == "sipun-double-level" else SITE_TERMINALS[family]
            terminal = terminal_map[site]
            if terminal is not None and terminal not in pins:
                raise ValueError(f"{cid}: missing terminal {terminal}")
            # Component IDs and terminal IDs are sourced, not invented labels
            # for potentials, wire colors, or electrical as-built claims.
            caption = short_text(cid, site, family)
            full_id = cid if terminal is None else f"{cid}:{terminal}"
            rows.append({
                "component_id": cid,
                "family": family,
                "site": site,
                "terminal_id": terminal,
                "text": caption,
                "full_terminal_ref": full_id,
                "text_status": "proposal",
                "component_status": state,
                "geometry_status": "awaiting_measured_receiver_profile",
                "print_status": "blocked_pending_fit_validation",
            })
    rows.sort(key=lambda r: (r["family"], r["component_id"], PROFILE_SITES[r["family"]].index(r["site"])))
    counts = dict(sorted(Counter(r["family"] for r in rows).items()))
    return {
        "format": "cabinet-marker-order/v1",
        "project_sha256": digest,
        "source_component_count": len(project["components"]),
        "marker_count": len(rows),
        "count_by_family": counts,
        "unclassified_terminal_like_components": sorted(unclassified),
        "rows": rows,
        "warnings": [
            "One-character A/B/C/D markings are reused on multiple double-level blocks and require nearby component identification; not safe as standalone unique labels.",
            "Per-component family bindings are provisional until actual manufacturer SKU is verified.",
            "Compact physical legends are provisional; inspect the full terminal reference in the manifest and confirm installed legibility.",
            "Snap-fit, side-down print orientation, breakaway bridges and CAD dimensions remain unqualified.",
            "Unclassified terminals and fuse blocks are excluded rather than silently assigned.",
        ],
    }


def from_file(path: str | Path, *, include_planned: bool = False) -> dict:
    return resolve(json.loads(Path(path).read_text(encoding="utf-8")), include_planned=include_planned)
