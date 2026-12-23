"""
Rack Validator, Phase 2: Comparing inventory JSON against expected .yaml files.

Python validate.py expected.yaml inventory_(Given G of memory).json. 

If passed, Exit code 0. If failed, exit code 1.
"""

import json
import sys
import yaml

def check(results, name, expected, actual, passed):
    results.append((name, str(expected), str(actual), "PASS" if passed else "FAIL"))

def size_gb(size):
    """Convert lsblk sizes like '20G', '512M', '54K' to GB."""
    units = {"B": 1 / 1024**3, "K": 1 / 1024**2, "M": 1 / 1024, "G": 1, "T": 1024}
    return float(size[:-1]) * units[size[-1]]

def validate(expected, inventory):
    results = []
    # CPU: Exact match
    want, got = expected["cpu"]["count"], inventory["cpu"]["count"]
    check(results, "CPU", want, got, want == got)

    # Memory: within a tolerance of 10%
    mem = expected["memory"]
    want, got = mem["total_mb"], inventory["memory"]["total_mb"]
    tolerance = want * mem["tolerance_pct"] / 100
    check(results, "Memory", want, got, abs(want - got) <= tolerance)

    # Disk: at least N GB detected within a tolerance of 10%

    disk = expected["disks"]
    big = [d["name"] for d in inventory["disks"] if size_gb(d["size"]) >= disk["min_size_gb"]]
    check(results, "Disk", f"{disk['min_count']}+ >= {disk['min_size_gb']}GB", len(big), len(big) >= disk["min_count"])

    # NICs: each required interface exists and is in the right state

    nics = {n["name"]: n["state"] for n in inventory["nics"]}
    for name in expected["nics"]["required"]:
        want, got = expected["nics"]["state"], nics.get(name, "MISSING")
        check(results, f"NIC {name}", want, got, want == got)

    return results

def main():
    if len(sys.argv) != 3:
        print("Usage: python validate.py expected.yaml inventory.json")

    with open(sys.argv[1]) as f:
        expected = yaml.safe_load(f)
    with open(sys.argv[2]) as f:
        inventory = json.load(f)

    results = validate(expected, inventory)

    print(f"Validation Results for {sys.argv[2]} against {sys.argv[1]}:")
    print(f"{'Checked':<10} {'Expected':<15} {'Actual':<15} {'Result':<10}")
    for row in results:
        print(f"{row[0]:<10} {row[1]:<15} {row[2]:<15} {row[3]:<10}")

    failed = sum(r[3] == "FAIL" for r in results)
    print(f"\nOVERALL: {'PASS' if failed == 0 else 'FAIL'} ({len(results) - failed}/{len(results)} checks passed)")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()