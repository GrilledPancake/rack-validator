# Mini Rack Validator

![Bash](https://img.shields.io/badge/Bash-inventory-4EAA25?logo=gnubash&logoColor=white)
![Python](https://img.shields.io/badge/Python-validation%20%26%20stress-3776AB?logo=python&logoColor=white)
![Status](https://img.shields.io/badge/status-Phase%203%20of%205%20complete-blue)

The Mini Rack Validator Project is a small self-learning project that mimics rack-level server testing. It collects a machine's hardware inventory, checks it against the expected configuration, stress tests the CPU, memory and disk, and reports pass or fail.

![Validator output for the 6 GB VM: all four checks pass](docs/images/validate-pass.svg)

## How it works

```mermaid
flowchart TD
    VM["Linux machine<br/>(Ubuntu VM)"] --> COLLECT["collect_inventory.sh<br/>CPU, memory, disks, network, BIOS"]
    COLLECT --> JSON[("inventory.json<br/>what is there")]
    YAML[("expected.yaml<br/>what should be there")] --> VALIDATE
    JSON --> VALIDATE["validate.py<br/>compares the two"]
    VALIDATE --> RESULT{"All checks pass?"}
    RESULT -->|Yes| STRESS["stress_test.py<br/>CPU, memory, disk burn-in"]
    RESULT -->|No| FAIL["FAIL<br/>exit code 1"]
    STRESS --> LOGS{"Tools passed and<br/>no new kernel errors?"}
    LOGS -->|Yes| PASS["PASS<br/>exit code 0"]
    LOGS -->|No| FAIL

    classDef file fill:#ddf4ff,stroke:#0969da,color:#0a3069
    classDef script fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef pass fill:#dafbe1,stroke:#1a7f37,color:#0f5323
    classDef fail fill:#ffebe9,stroke:#cf222e,color:#82071e
    class JSON,YAML file
    class COLLECT,VALIDATE,STRESS script
    class PASS pass
    class FAIL fail
```

## Quick start

**1. Collect the inventory** on the Linux machine (I use an Ubuntu VM via Multipass):

```bash
sudo apt install -y jq dmidecode python3-yaml stress-ng fio
sudo bash collect_inventory.sh inventory.json
```

**2. Validate it** against the expected configuration:

```bash
python3 validate.py expected.yaml inventory.json
```

No VM? Try it on one of the saved inventories in `sample_output/` (needs Python and PyYAML):

```bash
python3 validate.py expected.yaml sample_output/inventory_6G.json
```

**3. Stress test it** on the Linux machine:

```bash
sudo python3 stress_test.py stress.json
```

## Phase 2: What gets checked

The expected values live in `expected.yaml`, so you can change them to match your own machine.

| Check | Rule | Currently expected |
|---|---|---|
| CPU | Core count matches exactly | 1 core |
| Memory | Total is within the tolerance | 6,144 MB ± 10% |
| Disk | Enough disks of the minimum size | At least 1 disk of 20 GB or more |
| Network | Each required interface exists and is in the right state | `eth0` is `UP` |

### Experiment: catching a memory mismatch

I changed the VM's memory from 4G to 6G and reran the collection script. It detected the change (3,892 MB -> 5,898 MB).

With 6 GB as the expected configuration, the 6G inventory passes and the 4G one is caught:

![Validator output for the 4 GB VM: the memory check fails](docs/images/validate-fail.svg)

The 6G VM reports 5,898 MB rather than a full 6,144 MB, which is why the memory check has a tolerance.

My first run also failed for a different reason: `expected.yaml` said `state: up` while the machine reported `UP`. The validator caught a mistake in the config itself, so I fixed the config and reran it.

## Phase 3: Stress test and log scanning

`stress_test.py` is a burn-in test. It puts each part of the machine under load, then checks the kernel log for errors that appeared during the run.

| Test | Tool | What it does | Passes if |
|---|---|---|---|
| CPU | `stress-ng --cpu` | Runs every core at full load for 30 s and verifies the results | Exit code 0 |
| Memory | `stress-ng --vm` | Fills 60% of free memory with patterns and reads them back | Exit code 0, no mismatches |
| Disk | `fio` | 30 s of random 4 KB reads and writes on a 512 MB file | Exit code 0 |
| Kernel log | `dmesg --level=emerg,alert,crit,err` | Counts new error-level messages since the test started | 0 new errors |

The results are saved as JSON, and the script exits with code 0 (PASS) or 1 (FAIL), like `validate.py`.

**Result on the 6G VM:** all four tests passed with no new kernel errors ([`sample_output/stress_6G.json`](sample_output/stress_6G.json)). During the disk test, fio's live output showed roughly 1,000 to 1,500 read and write IOPS. That is far below a real server's NVMe drives, because the VM reaches the Mac's SSD through a virtualization layer.

**Making it fail on purpose:** during a run, write a fake error into the kernel log from a second terminal. The kernel log check should then FAIL:

```bash
echo "<3>test: simulated hardware error on DIMM A1" | sudo tee /dev/kmsg
```

## Project structure

```
.
├── collect_inventory.sh   # Phase 1: gathers hardware info as JSON
├── validate.py            # Phase 2: compares inventory to expectations
├── expected.yaml          # The expected configuration
├── stress_test.py         # Phase 3: CPU, memory, disk burn-in + kernel log scan
├── sample_output/         # Inventories and stress results from the lab VM
└── docs/images/           # Images used in this README
```

## Roadmap

- [x] Phase 1: Inventory collection (Bash, jq)
- [x] Phase 2: Comparing against the expected configuration (Python)
- [x] Phase 3: Stress test and log scanning (stress-ng, fio, dmesg)
- [ ] Phase 4: Rack-scale checks over Redfish (DMTF mockup server)
- [ ] Phase 5: Fault injection and pass/fail report
