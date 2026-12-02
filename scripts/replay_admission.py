#!/usr/bin/env python3
"""Replay the original scheduler/ablations and check their archived policy metrics."""
import copy
import inspect
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results/wp6-final-evaluation"
sys.path.insert(0, str(ROOT / "src"))
from research_enhancement import scheduler_v2 as scheduler


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def ablated_compute():
    # Same removal as the recorded COMET_WP6_Ablation.py. Do not edit frozen source.
    source = inspect.getsource(scheduler.decide)
    start = source.index('            compute = profile["compute"]')
    end = source.index('            if not point["correctness_pass"]:', start)
    replacement = """
            estimate = Estimate(
                memory_mib=memory["mean_mib"],
                p95_ms=point["p95_ms"],
                capacity_rps=capacity,
                error_rate=point["error_rate"],
                completion_rate=point["completion_rate"],
                compute_ratio=0.0,
                native_kernel_ns=0.0,
                wasmtime_kernel_ns=0.0,
                request_path_ns=0.0
            )
            explanation = {}

"""
    namespace = dict(vars(scheduler))
    exec(compile(source[:start] + replacement + source[end:], "compute_ablation", "exec"), namespace)
    return namespace["decide"]


def variants(profiles):
    no_density = copy.deepcopy(profiles)
    no_correction = copy.deepcopy(profiles)
    for backends in no_density.values():
        for profile in backends.values():
            single = scheduler.exact_point(profile["memory_by_tenant"], 1)
            for point in profile["memory_by_tenant"].values():
                point["mean_mib"] = single["mean_mib"]
                point["precision_ok"] = single["precision_ok"]
    for backends in no_correction.values():
        for profile in backends.values():
            profile["interpolation"]["p95_correction_factor"] = 1.0
    return {
        "Full COMET": (profiles, scheduler.decide),
        "no_compute_service_cost": (profiles, ablated_compute()),
        "no_memory_density": (no_density, scheduler.decide),
        "no_interpolation_correction": (no_correction, scheduler.decide),
    }


def evaluate_scenario(s, backend_choices, observed):
    measured = {b: observed[(s["model"], s["tenants"], s["offered_rps"], b)] for b in ("wasmtime", "docker")}
    budget, sla, max_error = (s[k] for k in ("memory_budget_mib", "sla_p95_ms", "max_error_rate"))
    def feasible(r):
        return None if not r["memory_complete"] else (
            r["correctness_pass"] and r["memory_pss_mib"] <= budget and r["p95_ms"] <= sla
            and r["error_rate"] <= max_error and r["completion_rate"] >= 1 - max_error
        )
    fs = {b: feasible(r) for b, r in measured.items()}
    known = all(v is not None for v in fs.values())
    eligible = [b for b, v in fs.items() if v is True]
    oracle = min(eligible, key=lambda b: (measured[b]["memory_pss_mib"], measured[b]["p95_ms"], b)) if eligible and known else None
    oracle_p95 = min(measured[b]["p95_ms"] for b in eligible) if eligible and known else None
    oracle_goodput = max(measured[b]["goodput_rps"] for b in eligible) if eligible and known else None
    choices = dict(backend_choices)
    if "Oracle" in choices:
        choices["Oracle"] = oracle
    out = {}
    for policy, backend in choices.items():
        r = measured.get(backend)
        admitted = backend is not None
        valid = fs[backend] if admitted else None
        correct = (valid is True if admitted else not eligible) if known else None
        out[policy] = {
            "backend": backend, "admitted": admitted, "admission_correct": correct,
            "p95_violation": r["p95_ms"] > sla if r else None,
            "memory_violation": r["memory_pss_mib"] > budget if r and r["memory_complete"] else None,
            "completion_rate": r["completion_rate"] if r else None,
            "latency_regret_pct": 100 * (r["p95_ms"] / oracle_p95 - 1) if r and valid is True and oracle_p95 else None,
            "throughput_regret_pct": 100 * (1 - r["goodput_rps"] / oracle_goodput) if r and valid is True and oracle_goodput else None,
        }
    return out


def summarize(name, rows):
    def mean(key):
        vals = [r[key] for r in rows if r[key] is not None]
        return sum(vals) / len(vals) if vals else None
    return {
        "policy": name, "scenarios": len(rows),
        "admitted": sum(r["admitted"] for r in rows),
        "rejected": sum(not r["admitted"] for r in rows),
        "wasmtime_selected": sum(r["backend"] == "wasmtime" for r in rows),
        "docker_selected": sum(r["backend"] == "docker" for r in rows),
        "correct_decisions": sum(r["admission_correct"] is True for r in rows),
        "incorrect_decisions": sum(r["admission_correct"] is False for r in rows),
        "unknown_decisions": sum(r["admission_correct"] is None for r in rows),
        "sla_violations": sum(r["p95_violation"] is True for r in rows),
        "memory_violations": sum(r["memory_violation"] is True for r in rows),
        "mean_completion_rate": mean("completion_rate"),
        "mean_latency_regret_pct": mean("latency_regret_pct"),
        "mean_throughput_regret_pct": mean("throughput_regret_pct"),
        "latency_regret_denominator": sum(r["latency_regret_pct"] is not None for r in rows),
        "throughput_regret_denominator": sum(r["throughput_regret_pct"] is not None for r in rows),
    }


def assert_metrics(actual, expected):
    for key in expected:
        if key == "policy":
            continue
        a, b = actual[key], expected[key]
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            equal = math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-10)
        else:
            equal = a == b
        if not equal:
            raise SystemExit(f"SUMMARY MISMATCH {actual['policy']}.{key}: {a!r} != {b!r}")


def replay():
    profiles = load(BASE / "WP6_SPARSE_PROFILES.json")["profiles"]
    prospective = load(BASE / "heldout/PROSPECTIVE_DECISIONS.json")["scenarios"]
    measured = load(BASE / "heldout/policy_comparison_final/HELDOUT_RESULTS.json")["results"]
    observed = {(r["model"], r["tenants"], r["offered_rps"], r["backend"]): r for r in measured}
    if len(prospective) != 108 or len(observed) != 24:
        raise SystemExit("Unexpected number of scenarios or measured conditions")
    original_policy = load(BASE / "heldout/policy_comparison_final/POLICY_SUMMARY.json")
    original_ablation = load(BASE / "ablation/ABLATION_SUMMARY.json")
    policy_summary = None
    ablation_summary = []
    checked_decisions = 0
    for name, (variant_profiles, decide) in variants(profiles).items():
        full = name == "Full COMET"
        archived = prospective if full else load(BASE / f"ablation/{name}_DECISIONS.json")["scenarios"]
        grouped = defaultdict(list)
        changed = 0
        for i, s in enumerate(prospective):
            result = decide(variant_profiles, s["model"], s["offered_rps"], s["tenants"], s["memory_budget_mib"], s["sla_p95_ms"], max_error_rate=s["max_error_rate"])
            expected = archived[i]["comet_decision"]
            for key in ("backend", "admitted"):
                if result[key] != expected[key]:
                    raise SystemExit(f"DECISION MISMATCH: {name}, scenario {i+1}, field {key}")
            checked_decisions += 1
            original = s["comet_decision"]
            changed += (result["backend"] != original["backend"] or result["admitted"] != original["admitted"])
            choices = {"COMET": result["backend"]}
            if full:
                choices = {"Wasmtime-only": "wasmtime", "Docker-only": "docker", "Best-static": s["best_static_backend"], "COMET": result["backend"], "Oracle": None}
            for policy, row in evaluate_scenario(s, choices, observed).items():
                grouped[policy].append(row)
        if full:
            policy_summary = [summarize(p, rows) for p, rows in grouped.items()]
            for actual, expected in zip(policy_summary, original_policy):
                if actual["policy"] != expected["policy"]:
                    raise SystemExit("Policy order mismatch")
                assert_metrics(actual, expected)
        summary = summarize(name, grouped["COMET"])
        summary["changed_decisions"] = changed
        summary["decision_accuracy_pct"] = 100 * summary["correct_decisions"] / summary["scenarios"]
        assert_metrics(summary, next(r for r in original_ablation if r["policy"] == name))
        ablation_summary.append(summary)
    print(f"PASS: {checked_decisions} policy choices (4 variants × 108 scenarios)")
    print("PASS: all five policy summaries and three ablation summaries match archived results")
    for title, rows in (("Full policy comparison", policy_summary), ("Ablation comparison", ablation_summary)):
        print("\n" + title)
        print(f"{'Policy / variant':30} {'Correct':>8} {'SLA':>5} {'Memory':>7} {'Latency regret %':>17} {'Regret n':>9}")
        for r in rows:
            regret = r["mean_latency_regret_pct"]
            formatted = "N/A" if regret is None else f"{regret:.4f}"
            print(f"{r['policy']:30} {r['correct_decisions']:>4}/108 {r['sla_violations']:>5} {r['memory_violations']:>7} {formatted:>17} {r['latency_regret_denominator']:>9}")
    print("Regret denominators count feasible admissions only. No live measurements were performed.")
    return {"scenarios": len(prospective), "observed_conditions": len(observed), "decision_choices_verified": checked_decisions, "policy_summaries": policy_summary, "ablation_summaries": ablation_summary}

if __name__ == "__main__":
    replay()
