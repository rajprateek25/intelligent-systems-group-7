# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Neighbourhood structures on machine sequences (Parts 3, 4, 6).

A solution is ``seqs``: a list with one Python list of operation ids per
machine.  A *move* is a tuple ``(kind, machine, i, j)``:

    ("swap",   k, i, j)  exchange positions i and j on machine k
    ("insert", k, i, j)  remove the op at position i and re-insert it at j

Neighbourhoods
    adj      random adjacent swap anywhere                 (blind, always feasible*)
    swap     random swap of two ops on one machine         (blind, may create cycles)
    insert   random insertion on one machine               (blind, may create cycles)
    N1       all adjacent swaps inside critical blocks     (van Laarhoven et al. 1992)
    N5       swap first/last pair of each critical block   (Nowicki & Smutnicki 1996)

(*) An adjacent swap of two ops that are not on a common path can still
    create a cycle through job arcs; we simply detect cycles in the evaluator
    and count such moves as infeasible.  N1 and N5 moves are provably always
    feasible, which is one of the reasons we prefer them.
"""
from __future__ import annotations

import numpy as np


def apply_move(seqs, move):
    kind, k, i, j = move
    new = list(seqs)              # shallow copy: only machine k is changed
    s = list(seqs[k])
    if kind == "swap":
        s[i], s[j] = s[j], s[i]
    else:
        op = s.pop(i)
        s.insert(j, op)
    new[k] = s
    return new


def _pos_lookup(seqs, mach):
    """position of every op inside its machine sequence"""
    pos = {}
    for seq in seqs:
        for p, o in enumerate(seq):
            pos[o] = p
    return pos


def critical_moves(ev, seqs, kind="N5", info=None):
    """All N1 or N5 moves of the current solution.

    ``info`` may carry a cached (head, mprev) pair of the current solution.
    Returns (moves, cmax).
    """
    if info is None:
        head, _, mprev, _ = ev.heads(seqs)
    else:
        head, mprev = info
    cmax, path, blocks = ev.critical_path(head, mprev)
    pos = _pos_lookup(seqs, ev.mach)
    moves = []
    for b_idx, blk in enumerate(blocks):
        k = ev.mach[blk[0]]
        if kind == "N1":
            for a in blk[:-1]:
                moves.append(("swap", k, pos[a], pos[a] + 1))
            continue
        first, last = b_idx == 0, b_idx == len(blocks) - 1
        pairs = set()
        if not first or len(blocks) == 1:
            pairs.add(pos[blk[0]])                 # swap the first two ops
        if not last or len(blocks) == 1:
            pairs.add(pos[blk[-2]])                # swap the last two ops
        if len(blk) == 2 and not first and not last:
            pairs = {pos[blk[0]]}
        for p in sorted(pairs):
            moves.append(("swap", k, p, p + 1))
    return moves, cmax


def random_move(seqs, kind, rng: np.random.Generator):
    """One random move of a blind neighbourhood."""
    k = int(rng.integers(len(seqs)))
    n = len(seqs[k])
    if kind == "adj":
        i = int(rng.integers(n - 1))
        return ("swap", k, i, i + 1)
    i, j = rng.choice(n, size=2, replace=False)
    return ("swap" if kind == "swap" else "insert", k, int(i), int(j))


def sample_moves(seqs, kind, rng, size):
    return [random_move(seqs, kind, rng) for _ in range(size)]


BLIND = ("adj", "swap", "insert")
CRITICAL = ("N1", "N5")
