"""M02 — Topological sort (Kahn) con priority como tiebreaker."""
from __future__ import annotations

import heapq
from typing import Iterable

from .concepto import Concepto
from .exceptions import CicloDetectadoError


def topological_sort(conceptos: Iterable[Concepto]) -> list[Concepto]:
    nodes = {c.concept_code: c for c in conceptos}
    indeg: dict[str, int] = {code: 0 for code in nodes}
    edges: dict[str, list[str]] = {code: [] for code in nodes}

    for c in nodes.values():
        for dep in c.depends_on:
            if dep not in nodes:
                # Variable de sistema o externo: no lo incluimos en el grafo
                continue
            edges[dep].append(c.concept_code)
            indeg[c.concept_code] += 1

    # Heap por (priority, concept_code) para tiebreak determinístico
    heap: list[tuple[int, str]] = []
    for code, d in indeg.items():
        if d == 0:
            heapq.heappush(heap, (nodes[code].priority, code))

    out: list[Concepto] = []
    while heap:
        _, code = heapq.heappop(heap)
        out.append(nodes[code])
        for v in edges[code]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, (nodes[v].priority, v))

    if len(out) != len(nodes):
        ciclados = [code for code, d in indeg.items() if d > 0]
        raise CicloDetectadoError(ciclados)
    return out
