from typing import List, Dict, Any, Tuple, Optional
import random
import copy
import time

HARD_PENALTY = 1000
SOFT_PENALTY_JUMMAH = 10
SOFT_PENALTY_LOAD = 20
SOFT_PENALTY_GAP = 5

DAYS = ["SENIN", "SELASA", "RABU", "KAMIS", "JUMAT"]
NUM_DAYS = 5
NUM_SESSIONS = 10
SESSION_INDEX = {"I": 0, "II": 1, "III": 2, "IV": 3, "V": 4, "VI": 5, "VII": 6, "VIII": 7, "IX": 8, "X": 9}
# Jumat forbidden sessions: V (11.20-12.10) and VI (12.10-13.00) -> indices 4, 5
JUMMAH_FORBIDDEN = {4, 5}


class Gene:
    __slots__ = ("pengampu_id", "mk_id", "dosen_id", "kelas", "sks", "ruang_id",
                 "hari", "sesi", "semester", "is_praktikum")

    def __init__(self, pengampu_id, mk_id, dosen_id, kelas, sks, ruang_id,
                 hari, sesi, semester, is_praktikum):
        self.pengampu_id = pengampu_id
        self.mk_id = mk_id
        self.dosen_id = dosen_id
        self.kelas = kelas
        self.sks = sks
        self.ruang_id = ruang_id
        self.hari = hari  # 0-4
        self.sesi = sesi  # 0-9 start
        self.semester = semester
        self.is_praktikum = is_praktikum

    def clone(self):
        g = Gene(self.pengampu_id, self.mk_id, self.dosen_id, self.kelas,
                 self.sks, self.ruang_id, self.hari, self.sesi,
                 self.semester, self.is_praktikum)
        return g

    def occupied_sessions(self) -> List[int]:
        return list(range(self.sesi, self.sesi + self.sks))

    def fits_day(self) -> bool:
        return self.sesi + self.sks - 1 <= NUM_SESSIONS - 1


class Schedule:
    def __init__(self, genes: List[Gene]):
        self.genes = genes
        self.fitness = 0.0
        self.total_penalti = 0
        self.hard_violations = 0
        self.soft_violations = 0

    def clone(self):
        return Schedule([g.clone() for g in self.genes])


class GAEngine:
    def __init__(self, pengampuns: List[Dict], ruangs: List[Dict],
                 pop_size: int = 100, pc: float = 0.80, pm: float = 0.05,
                 max_gen: int = 1000, target_fitness: float = 1.00,
                 semester: Optional[str] = None, tahun_ajar: str = "2026/2027"):
        self.pengampuns = pengampuns
        self.ruangs = ruangs
        self.pop_size = pop_size
        self.pc = pc
        self.pm = pm
        self.max_gen = max_gen
        self.target_fitness = target_fitness
        self.semester = semester
        self.tahun_ajar = tahun_ajar
        self.teori_ruangs = [r for r in ruangs if r["jenis_ruang"] != "Lab TI"]
        self.lab_ruangs = [r for r in ruangs if r["jenis_ruang"] == "Lab TI"]
        self.all_ruangs = ruangs
        self._mk_by_id = {p["id_mk"]: p for p in pengampuns}

    # ---------------- Initialization ----------------
    def _random_gene(self, p: Dict) -> Gene:
        mk = self._mk_by_id.get(p["id_mk"], {})
        is_praktikum = bool(mk.get("is_praktikum", False))
        sks = int(p.get("sks", 1))
        if is_praktikum and self.lab_ruangs:
            ruang = random.choice(self.lab_ruangs)["id"]
        elif self.all_ruangs:
            ruang = random.choice(self.all_ruangs)["id"]
        else:
            ruang = 0
        hari = random.randint(0, NUM_DAYS - 1)
        max_sesi = max(0, NUM_SESSIONS - sks)
        sesi = random.randint(0, max_sesi)
        return Gene(
            pengampu_id=p["id"], mk_id=p["id_mk"], dosen_id=p["id_dosen"],
            kelas=p["kelas"], sks=sks, ruang_id=ruang,
            hari=hari, sesi=sesi,
            semester=mk.get("semester", ""),
            is_praktikum=is_praktikum,
        )

    def _random_schedule(self) -> Schedule:
        genes = [self._random_gene(p) for p in self.pengampuns]
        return Schedule(genes)

    # ---------------- Fitness ----------------
    def evaluate(self, schedule: Schedule) -> Tuple[float, int, int, int]:
        hard = 0
        soft = 0

        # Index occupancy: (hari, sesi) -> {'dosen': {id: [gene_idx]}, 'ruang': {id: [gene_idx]},
        #                                      'kelas_sem': {(sem, kelas): [gene_idx]}}
        grid = {}
        for gi, g in enumerate(schedule.genes):
            if not g.fits_day():
                hard += 1
                continue
            for s in g.occupied_sessions():
                key = (g.hari, s)
                cell = grid.setdefault(key, {"dosen": {}, "ruang": {}, "ks": {}})
                cell["dosen"].setdefault(g.dosen_id, []).append(gi)
                cell["ruang"].setdefault(g.ruang_id, []).append(gi)
                cell["ks"].setdefault((g.semester, g.kelas), []).append(gi)

        # Hard: dosen conflict
        for key, cell in grid.items():
            for didx, gids in cell["dosen"].items():
                if len(gids) > 1:
                    hard += len(gids) - 1
            # Hard: ruang conflict
            for ridx, gids in cell["ruang"].items():
                if len(gids) > 1:
                    hard += len(gids) - 1
            # Hard: kelas-semester conflict
            for ksidx, gids in cell["ks"].items():
                if len(gids) > 1:
                    hard += len(gids) - 1

        # Hard: praktikum must be Lab TI
        ruang_jenis = {r["id"]: r["jenis_ruang"] for r in self.ruangs}
        ruang_cap = {r["id"]: r["kapasitas"] for r in self.ruangs}
        for g in schedule.genes:
            if g.is_praktikum and ruang_jenis.get(g.ruang_id) != "Lab TI":
                hard += 1

        # Soft: Jumat forbidden
        for g in schedule.genes:
            if g.hari == 4:  # JUMAT
                for s in g.occupied_sessions():
                    if s in JUMMAH_FORBIDDEN:
                        soft += SOFT_PENALTY_JUMMAH

        # Soft: dosen load <= 6 SKS per day
        dosen_day_load = {}
        for g in schedule.genes:
            dosen_day_load.setdefault((g.dosen_id, g.hari), 0)
            dosen_day_load[(g.dosen_id, g.hari)] += g.sks
        for (_, _), load in dosen_day_load.items():
            if load > 6:
                soft += SOFT_PENALTY_LOAD * (load - 6)

        # Soft: minimize gaps per kelas-semester per day
        ks_day_sessions = {}
        for g in schedule.genes:
            ks_day_sessions.setdefault((g.semester, g.kelas, g.hari), [])
            ks_day_sessions[(g.semester, g.kelas, g.hari)].extend(g.occupied_sessions())
        for key, sess_list in ks_day_sessions.items():
            sess_list = sorted(set(sess_list))
            if len(sess_list) > 1:
                gaps = 0
                for i in range(len(sess_list) - 1):
                    gaps += (sess_list[i + 1] - sess_list[i] - 1)
                soft += SOFT_PENALTY_GAP * gaps

        total_penalti = hard * HARD_PENALTY + soft
        fitness = 1.0 / (1.0 + total_penalti)
        schedule.fitness = fitness
        schedule.total_penalti = total_penalti
        schedule.hard_violations = hard
        schedule.soft_violations = soft
        return fitness, total_penalti, hard, soft

    # ---------------- Selection ----------------
    def _roulette_select(self, population: List[Schedule], fitnesses: List[float]) -> Schedule:
        total = sum(fitnesses)
        if total <= 0:
            return random.choice(population)
        pick = random.random() * total
        current = 0.0
        for ind, fit in zip(population, fitnesses):
            current += fit
            if current >= pick:
                return ind.clone()
        return population[-1].clone()

    # ---------------- Crossover ----------------
    def _crossover(self, p1: Schedule, p2: Schedule) -> Tuple[Schedule, Schedule]:
        n = len(p1.genes)
        if n < 3:
            return p1.clone(), p2.clone()
        pts = sorted(random.sample(range(1, n), 2))
        c1 = Schedule([])
        c2 = Schedule([])
        c1.genes = p1.genes[:pts[0]] + p2.genes[pts[0]:pts[1]] + p1.genes[pts[1]:]
        c2.genes = p2.genes[:pts[0]] + p1.genes[pts[0]:pts[1]] + p2.genes[pts[1]:]
        return c1, c2

    # ---------------- Mutation (repetitive on conflicting genes) ----------------
    def _mutate(self, schedule: Schedule, ruangs_by_jenis: Dict[str, List[Dict]]) -> Schedule:
        # Evaluate to find conflicting genes
        _, _, hard, _ = self.evaluate(schedule)
        if hard == 0:
            return schedule
        # Identify genes involved in conflicts
        conflict_gene_idx = set()
        grid = {}
        for gi, g in enumerate(schedule.genes):
            if not g.fits_day():
                conflict_gene_idx.add(gi)
                continue
            for s in g.occupied_sessions():
                key = (g.hari, s)
                cell = grid.setdefault(key, {"dosen": {}, "ruang": {}, "ks": {}})
                cell["dosen"].setdefault(g.dosen_id, []).append(gi)
                cell["ruang"].setdefault(g.ruang_id, []).append(gi)
                cell["ks"].setdefault((g.semester, g.kelas), []).append(gi)
        for cell in grid.values():
            for gids in cell["dosen"].values():
                if len(gids) > 1:
                    conflict_gene_idx.update(gids)
            for gids in cell["ruang"].values():
                if len(gids) > 1:
                    conflict_gene_idx.update(gids)
            for gids in cell["ks"].values():
                if len(gids) > 1:
                    conflict_gene_idx.update(gids)
        ruang_jenis = {r["id"]: r["jenis_ruang"] for r in self.ruangs}
        for gi in conflict_gene_idx:
            if random.random() < self.pm:
                g = schedule.genes[gi]
                p = next((pp for pp in self.pengampuns if pp["id"] == g.pengampu_id), None)
                is_praktikum = g.is_praktikum
                pool = self.lab_ruangs if is_praktikum else self.teori_ruangs
                if not pool:
                    pool = self.all_ruangs
                new_ruang = random.choice(pool)["id"]
                new_hari = random.randint(0, NUM_DAYS - 1)
                max_sesi = max(0, NUM_SESSIONS - g.sks)
                new_sesi = random.randint(0, max_sesi)
                g.ruang_id = new_ruang
                g.hari = new_hari
                g.sesi = new_sesi
        return schedule

    # ---------------- Run ----------------
    def run(self, progress_cb=None, time_limit: Optional[float] = None) -> Dict[str, Any]:
        population = [self._random_schedule() for _ in range(self.pop_size)]
        best = None
        best_fitness = -1.0
        history = []

        start = time.time()
        for gen in range(1, self.max_gen + 1):
            fitnesses = []
            for ind in population:
                fit, _, _, _ = self.evaluate(ind)
                fitnesses.append(fit)
                if fit > best_fitness:
                    best_fitness = fit
                    best = ind.clone()
            history.append({"gen": gen, "fitness": best_fitness,
                            "penalty": best.total_penalti if best else 0})

            if progress_cb:
                progress_cb(gen, best_fitness, best.total_penalti if best else 0)

            if best_fitness >= self.target_fitness:
                break
            if time_limit and time.time() - start >= time_limit:
                break

            # Elitism: keep best
            new_population = [best.clone()] if best else []

            while len(new_population) < self.pop_size:
                p1 = self._roulette_select(population, fitnesses)
                p2 = self._roulette_select(population, fitnesses)
                if random.random() < self.pc:
                    c1, c2 = self._crossover(p1, p2)
                else:
                    c1, c2 = p1.clone(), p2.clone()
                c1 = self._mutate(c1, {})
                c2 = self._mutate(c2, {})
                new_population.extend([c1, c2])

            population = new_population[:self.pop_size]

        # Final eval of best
        if best:
            self.evaluate(best)

        result = {
            "best_fitness": best.fitness if best else 0.0,
            "total_penalti": best.total_penalti if best else 0,
            "hard_violations": best.hard_violations if best else 0,
            "soft_violations": best.soft_violations if best else 0,
            "generations": gen,
            "genes": [
                {
                    "pengampu_id": g.pengampu_id,
                    "mk_id": g.mk_id,
                    "dosen_id": g.dosen_id,
                    "kelas": g.kelas,
                    "sks": g.sks,
                    "ruang_id": g.ruang_id,
                    "hari": DAYS[g.hari],
                    "sesi_mulai": _sesi_label(g.sesi),
                    "durasi_sesi": g.sks,
                    "semester": g.semester,
                    "is_praktikum": g.is_praktikum,
                }
                for g in (best.genes if best else [])
            ],
            "history": history,
            "elapsed_seconds": round(time.time() - start, 2),
        }
        return result

    def _is_praktikum_for(self, mk_id: int) -> bool:
        mk = self._mk_by_id.get(mk_id, {})
        return bool(mk.get("is_praktikum", False))


def _sesi_label(idx: int) -> str:
    labels = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
    return labels[idx] if 0 <= idx < len(labels) else str(idx)


def run_ga(pengampuns: List[Dict], ruangs: List[Dict], config: Dict[str, Any],
           semester: Optional[str] = None, tahun_ajar: str = "2026/2027",
           progress_cb=None, time_limit: Optional[float] = None) -> Dict[str, Any]:
    engine = GAEngine(
        pengampuns=pengampuns,
        ruangs=ruangs,
        pop_size=int(config.get("pop_size", 100)),
        pc=float(config.get("pc", 0.80)),
        pm=float(config.get("pm", 0.05)),
        max_gen=int(config.get("max_gen", 1000)),
        target_fitness=float(config.get("target_fitness", 1.00)),
        semester=semester,
        tahun_ajar=tahun_ajar,
    )
    return engine.run(progress_cb=progress_cb, time_limit=time_limit)
