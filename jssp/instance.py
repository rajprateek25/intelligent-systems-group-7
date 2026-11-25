# [AI-assisted] First version generated with Claude (Anthropic); see the AI-use statement in the report.
"""Problem model: loading JSSP benchmark instances from JSON.

Design decision (see report, Sec. 2.1): operations are stored in *flat* numpy
arrays indexed by a global operation id ``o``.  Every algorithm in the
project works on these integer ids instead of on Python objects, which keeps
the hot loops (decoders, longest-path evaluation) cheap and lets us use
vectorised numpy expressions wherever the computation is not inherently
sequential.

    job_of[o]    job the operation belongs to
    pos_of[o]    position of the operation inside its job (0 = first)
    machine[o]   resource the operation needs
    dur[o]       processing time
    job_first[j] id of the first operation of job j (ops of a job are contiguous)
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np


@dataclass
class Instance:
    name: str
    n_jobs: int
    n_machines: int
    job_of: np.ndarray
    pos_of: np.ndarray
    machine: np.ndarray
    dur: np.ndarray
    job_first: np.ndarray          # length n_jobs + 1 (CSR style offsets)
    machine_ids: list = field(default_factory=list)  # original resource ids
    due: np.ndarray | None = None  # due dates (generated, see make_due_dates)

    # ------------------------------------------------------------------ sizes
    @property
    def n_ops(self) -> int:
        return int(self.dur.shape[0])

    def job_ops(self, j: int) -> range:
        return range(int(self.job_first[j]), int(self.job_first[j + 1]))

    @property
    def job_work(self) -> np.ndarray:
        """Total processing time of every job (vectorised segment sum)."""
        return np.add.reduceat(self.dur, self.job_first[:-1])

    @property
    def machine_work(self) -> np.ndarray:
        return np.bincount(self.machine, weights=self.dur, minlength=self.n_machines).astype(int)

    @property
    def lower_bound(self) -> int:
        """Trivial makespan lower bound: max(longest job, most loaded machine)."""
        return int(max(self.job_work.max(), self.machine_work.max()))

    @property
    def next_in_job(self) -> np.ndarray:
        """Job successor of each op, -1 for the last op of a job."""
        nxt = np.arange(1, self.n_ops + 1)
        nxt[self.job_first[1:] - 1] = -1
        return nxt

    @property
    def prev_in_job(self) -> np.ndarray:
        prv = np.arange(-1, self.n_ops - 1)
        prv[self.job_first[:-1]] = -1
        return prv

    def tails(self) -> np.ndarray:
        """Remaining work of the job *after* each op (used for bounds/rules)."""
        t = np.zeros(self.n_ops, dtype=int)
        for j in range(self.n_jobs):
            ops = np.arange(self.job_first[j], self.job_first[j + 1])
            # reverse cumulative sum minus own duration
            t[ops] = np.cumsum(self.dur[ops][::-1])[::-1] - self.dur[ops]
        return t

    @property
    def size_class(self) -> str:
        return f"{self.n_jobs}x{self.n_machines}"

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"Instance({self.name}, {self.n_jobs}x{self.n_machines}, LB={self.lower_bound})"


# --------------------------------------------------------------------------
# loading
# --------------------------------------------------------------------------
def load_instance(path: str | Path, due_factor_range=(1.2, 2.0), seed: int | None = None) -> Instance:
    """Parse one benchmark file of the course format.

    The file lists ``resources`` (ids) and ``jobs`` (each with operations that
    carry ``index``, ``duration`` and ``resource``).  We sort operations by
    ``index`` instead of trusting the file order, and re-map resource ids to
    0..m-1 so that machines can index numpy arrays directly.
    """
    path = Path(path)
    with open(path) as fh:
        raw = json.load(fh)

    machine_ids = sorted(r["id"] for r in raw["resources"])
    m_index = {mid: k for k, mid in enumerate(machine_ids)}

    jobs = sorted(raw["jobs"], key=lambda j: j["id"])
    job_of, pos_of, machine, dur, first = [], [], [], [], [0]
    for j, job in enumerate(jobs):
        ops = sorted(job["operations"], key=lambda o: o["index"])
        for k, op in enumerate(ops):
            job_of.append(j)
            pos_of.append(k)
            machine.append(m_index[op["resource"]])
            dur.append(int(op["duration"]))
        first.append(len(dur))

    name = path.stem.split("_")[0]
    inst = Instance(
        name=name,
        n_jobs=len(jobs),
        n_machines=len(machine_ids),
        job_of=np.asarray(job_of, dtype=int),
        pos_of=np.asarray(pos_of, dtype=int),
        machine=np.asarray(machine, dtype=int),
        dur=np.asarray(dur, dtype=int),
        job_first=np.asarray(first, dtype=int),
        machine_ids=machine_ids,
    )
    inst.due = make_due_dates(inst, due_factor_range, seed)
    return inst


def make_due_dates(inst: Instance, factor_range=(1.2, 2.0), seed: int | None = None) -> np.ndarray:
    """Generate reproducible due dates (the JSON files contain none).

    d_j = round(k_j * P_j) with P_j the total work of job j and
    k_j ~ U(factor_range).  A plain TWK rule (constant k) would make EDD
    identical to "shortest total job work first", so we draw k_j per job.
    The RNG is seeded from the instance name -> every run sees the same dates.
    """
    if seed is None:
        seed = sum(ord(c) * (i + 1) for i, c in enumerate(inst.name))
    rng = np.random.default_rng(seed)
    k = rng.uniform(*factor_range, size=inst.n_jobs)
    return np.rint(k * inst.job_work).astype(int)


def find_instance(name: str, data_dir: str | Path) -> Path:
    """Resolve a short name such as ``ft10`` to its JSON file."""
    data_dir = Path(data_dir)
    hits = [p for p in data_dir.glob("*.json") if p.stem.split("_")[0] == name]
    if not hits:
        raise FileNotFoundError(f"no benchmark called {name!r} in {data_dir}")
    return hits[0]


def list_instances(data_dir: str | Path) -> list[Path]:
    def key(p: Path):
        m = re.match(r"([a-z]+)(\d+)", p.stem)
        return (m.group(1), int(m.group(2))) if m else (p.stem, 0)
    return sorted(Path(data_dir).glob("*.json"), key=key)


# Best known makespans (proven optimum where known, otherwise best known upper
# bound) as listed in the JSPLIB collection (github.com/tamy0612/JSPLIB),
# retrieved 2026-11-23.  Only used to report relative gaps.
BKS = {
    "ft06": 55, "ft10": 930, "ft20": 1165, "la01": 666, "la02": 655,
    "la03": 597, "la04": 590, "la05": 593, "la06": 926, "la07": 890,
    "la08": 863, "la09": 951, "la10": 958, "la11": 1222, "la12": 1039,
    "la13": 1150, "la14": 1292, "la15": 1207, "la16": 945, "la17": 784,
    "la18": 848, "la19": 842, "la20": 902, "la21": 1046, "la22": 927,
    "la23": 1032, "la24": 935, "la25": 977, "la26": 1218, "la27": 1235,
    "la28": 1216, "la29": 1152, "la30": 1355, "la31": 1784, "la32": 1850,
    "la33": 1719, "la34": 1721, "la35": 1888, "la36": 1268, "la37": 1397,
    "la38": 1196, "la39": 1233, "la40": 1222, "abz5": 1234, "abz6": 943,
    "abz7": 656, "abz8": 665, "abz9": 679, "orb01": 1059, "orb02": 888,
    "orb03": 1005, "orb04": 1005, "orb05": 887, "orb06": 1010, "orb07": 397,
    "orb08": 899, "orb09": 934, "orb10": 944, "yn1": 885, "yn2": 909,
    "yn3": 892, "yn4": 968, "swv01": 1407, "swv02": 1475, "swv03": 1398,
    "swv04": 1474, "swv05": 1424, "swv06": 1678, "swv07": 1600, "swv08": 1763,
    "swv09": 1661, "swv10": 1767, "swv11": 2991, "swv12": 3003, "swv13": 3104,
    "swv14": 2968, "swv15": 2904, "swv16": 2924, "swv17": 2794, "swv18": 2852,
    "swv19": 2843, "swv20": 2823,
}
# instances whose BKS is a proven optimum (all others: best known upper bound)
OPTIMAL = set(['abz5', 'abz6', 'abz7', 'ft06', 'ft10', 'ft20', 'la01', 'la02', 'la03', 'la04', 'la05', 'la06', 'la07', 'la08', 'la09', 'la10', 'la11', 'la12', 'la13', 'la14', 'la15', 'la16', 'la17', 'la18', 'la19', 'la20', 'la21', 'la22', 'la23', 'la24', 'la25', 'la26', 'la27', 'la28', 'la29', 'la30', 'la31', 'la32', 'la33', 'la34', 'la35', 'la36', 'la37', 'la38', 'la39', 'la40', 'orb01', 'orb02', 'orb03', 'orb04', 'orb05', 'orb06', 'orb07', 'orb08', 'orb09', 'orb10', 'swv01', 'swv02', 'swv05', 'swv13', 'swv14', 'swv16', 'swv17', 'swv18', 'swv19', 'swv20'])
