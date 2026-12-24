import json
import shutil
import subprocess
import sys
from pathlib import Path

def run(cmd):
    """ Running the command and retyrning the exit code (127).
    """
    if shutil.which(cmd[0]) is None:
        print(f"Missing tool: {cmd[0]} (sudo apt install -y stress-ng fio)")
        return 127
    return subprocess.run(cmd).returncode
    
def kernel_errors():
    """counting kernel errors in the kernel log
    """
    out = subprocess.run(["dmesg", "--level=emerg,alert,crit,err"],
        capture_output=True, text=True, check=True,
    ).stdout
    return len(out.splitlines())
    
def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "stress.json"
    before = kernel_errors()

    print(f"Running stress tests, results will be saved to {out}")

    print("CPU stress test:")
    cpu = run(["stress-ng", "--cpu", "0", "--verify", "--timeout", "30s"])

    print("Memory stress test:")
    memory = run(["stress-ng", "--vm", "1", "--vm-bytes", "60%", "--verify", "--timeout", "30s"])

    print("Disk stress test:")
    disk = run(["fio", "--name=disk", "--filename=fio.tmp", "--size=512M", "--rw=randrw", "--bs=4k", "--direct=1", "--time_based", "--runtime=30", "--output-format=json", "--output=fio.json"])
    
    results = {
        "cpu_exit": cpu,
        "memory_exit": memory,
        "disk_exit": disk,
        "new_kernel_errors": kernel_errors() - before,
    }
        
    # Verdict: every tool exited cleanly and no new kernel errors appeared
    passed = (cpu == 0 and memory == 0 and disk == 0
              and results["new_kernel_errors"] == 0)
    results["overall"] = "PASS" if passed else "FAIL"

    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))
    print(f"Saved results to {out}")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
