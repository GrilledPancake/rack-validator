import json
import subprocess

def run(cmd):
    """ Running the command and retyrning the exit code.
    """
    return subprocess.run(cmd).returncode
    
def kernel_errors():
    """counting kernel errors in the kernel log
    """
    out = subprocess.run(["dmesg", "--level=emerg,alert,crit,err"],
        capture_output=True, text=True, check=True,
    ).stdout
    return len(out.splitlines())
    
def main():
    before = kernel_errors()
    
    results = {
        "cpu_exit": run(["stress-ng", "--cpu", "0", "--verify", "--timeout", "30s"]),
        
        "memory_exit": run(["stress-ng", "--vm", "1", "--vm-bytes", "60%", "--verify", "--timeout", "30s"]),
        
        "disk_exit": run(["fio", "--name=disk", "--filename=fio.tmp", "--size=512M", "--rw=randrw", "--bs=4k", "--direct=1", "--time_based", "--runtime=30", "--output-format=json", "--output=fio.json"]),
    }
        
    results["new_kernel_errors"] = kernel_errors() - before

    with open("stress.json", "w") as f:
        json.dump(results, f, indent=2)
        
if __name__ == "__main__":
    main()
