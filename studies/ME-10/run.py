"""Reproducible computational pilot. Only --capture writes, once."""
import argparse
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    protocol = ROOT / "protocol.json"
    spec = json.loads(protocol.read_bytes())
    inputs = {path.name: digest(path) for path in ROOT.glob("ME-*.json")}
    require(inputs == spec.get("inputs_sha256", {}), "exchange fixture mismatch")
    result = {
        "id": spec["id"], "version": spec["version"], "evidence": spec["evidence"],
        "protocol_sha256": digest(protocol), "code_sha256": digest(Path(__file__)),
        "inputs_sha256": inputs, **experiment(),
    }
    output = ROOT / "result.json"
    data = encode(result)
    if args.capture:
        with output.open("x", encoding="utf-8") as file:
            file.write(data)
    else:
        require(output.read_bytes() == data.encode(), "result mismatch")
    print(encode(result["summary"]), end="")


GAS = 0.287  # kJ/(kg K)


def root(function):
    lo, hi = 1, 5000
    require(function(lo) < 0 < function(hi), "temperature bracket")
    for _ in range(60):
        t = 0.5 * (lo + hi)
        if function(t) < 0:
            lo = t
        else:
            hi = t
    return (lo + hi) / 2


def cycle(ratio, inlet, heat, slope, audit=False):
    a = 0.718 - 300 * slope

    def energy(t):
        return a*t + slope*t*t/2

    def entropy(t, start):
        return a * math.log(t/start) + slope * (t - start)

    offset = GAS * math.log(ratio)
    compressed = root(lambda t: entropy(t, inlet) - offset)
    peak = root(lambda t: energy(t) - energy(compressed) - heat)
    expanded = root(lambda t: entropy(t, peak) + offset)
    pressure = 100 * ratio * peak / inlet
    work = energy(peak) - energy(expanded) - energy(compressed) + energy(inlet)
    efficiency = work / heat
    residual = abs(work + energy(expanded) - energy(inlet) - heat)
    s_error = max(abs(entropy(compressed, inlet) - offset), abs(entropy(expanded, peak) + offset))
    require(residual < 1e-8 and s_error < 1e-10, "energy or entropy mismatch")
    if slope == 0:
        require(abs(efficiency - (1 - ratio**(-GAS/0.718))) < 1e-10, "Otto limit")
    error = None
    if audit:
        # Integrate p dV = R T d(log V) on uniformly spaced log-volume intervals.
        total = 0
        for start, direction in ((inlet, -1), (peak, 1)):
            for i in range(80):
                change = direction * (i + 0.5) * math.log(ratio) / 80
                midpoint = root(lambda t: entropy(t, start) + GAS * change)
                total += GAS * midpoint * direction * math.log(ratio) / 80
        error = abs(work - total) / work
        require(error < 1e-4, "work quadrature mismatch")
    return {"efficiency": efficiency, "peak_K": peak, "pressure_kPa": pressure,
            "pass": peak <= 2250 and pressure <= 7500,
            "energy_error_kJ_kg": residual, "entropy_error_kJ_kg_K": s_error, "pdv_error": error}


def experiment():
    train = [(300, 1000), (305, 1050)]
    hold = [(t, q) for t in (280, 320, 350) for q in (950, 1075, 1150)]
    grid = [i / 2 for i in range(12, 31)]
    cases, summary = [], {}
    for name, slope in (("constant", 0), ("variable", 0.00013)):
        feasible = [r for r in grid if all(cycle(r, t, q, slope)["pass"] for t, q in train)]
        ratio = max(feasible, key=lambda r: sum(cycle(r, t, q, slope)["efficiency"] for t, q in train))
        summary[name + "_ratio"] = ratio
        for target, b in (("constant", 0), ("variable", 0.00013), ("steeper", 0.00017)):
            rows = []
            for t, q in hold:
                stats = cycle(ratio, t, q, b, audit=True)
                rows.append(stats)
                cases.append({"arm": name, "model": target, "inlet_K": t, "heat_kJ_kg": q, **stats})
            prefix = name + "_on_" + target
            summary[prefix + "_violations"] = sum(not r["pass"] for r in rows)
            summary[prefix + "_mean_efficiency"] = round(sum(r["efficiency"] for r in rows) / len(rows), 6)
    return {"summary": summary, "cases": cases,
            "checks": {"constant_cv_formula": True, "max_pdv_rel_error": max(r["pdv_error"] for r in cases),
                       "max_entropy_error": max(r["entropy_error_kJ_kg_K"] for r in cases)}}



if __name__ == "__main__":
    main()
