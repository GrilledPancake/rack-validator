# Mini Rack Validator

![Bash](https://img.shields.io/badge/Bash-inventory-4EAA25?logo=gnubash&logoColor=white)
![Python](https://img.shields.io/badge/Python-validation-3776AB?logo=python&logoColor=white)
![Status](https://img.shields.io/badge/status-Phase%202%20of%205%20complete-blue)

The Mini Rack Validator Project is a small self-learning project that mimics rack-level server testing. It collects a machine's hardware inventory, checks it against the expected configuration, and reports pass or fail. Stress testing and a visual report of how far off the results are come next.

![Validator output for the 6 GB VM: all four checks pass](docs/images/validate-pass.svg)

<!-- PHOTOS: put your image in docs/images/, then move this line out of the comment:
![My lab setup](docs/images/lab-setup.jpg)
-->

## How it works

```mermaid
flowchart TD
    VM["Linux machine<br/>(Ubuntu VM)"] --> COLLECT["collect_inventory.sh<br/>CPU, memory, disks, network, BIOS"]
    COLLECT --> JSON[("inventory.json<br/>what is there")]
    YAML[("expected.yaml<br/>what should be there")] --> VALIDATE
    JSON --> VALIDATE["validate.py<br/>compares the two"]
    VALIDATE --> RESULT{"All checks pass?"}
    RESULT -->|Yes| PASS["PASS<br/>exit code 0"]
    RESULT -->|No| FAIL["FAIL<br/>exit code 1"]

    classDef file fill:#ddf4ff,stroke:#0969da,color:#0a3069
    classDef script fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef pass fill:#dafbe1,stroke:#1a7f37,color:#0f5323
    classDef fail fill:#ffebe9,stroke:#cf222e,color:#82071e
    class JSON,YAML file
    class COLLECT,VALIDATE script
    class PASS pass
    class FAIL fail
```

## Quick start

**1. Collect the inventory** on the Linux machine (I use an Ubuntu VM via Multipass):

```bash
sudo apt install -y jq dmidecode python3-yaml
sudo bash collect_inventory.sh inventory.json
```

<<<<<<< HEAD
## Phase 2: Comparing against expected config and expectation (done)
'validate.py' is a python file that checks each segment of our virtual machine. It compares the CPU, Memory, Disk, and NICS to the expected settings according to 'expected.yaml'. After each test, it will print PASS or FAIL depending on what it sees. A test has been ran by a change on the Memory, set to 4G rather than the expected 6G. The validation step properly flags and fails the memory comparison. <img width="495" height="189" alt="Screenshot 2026-12-23 at 7 58 11 AM" src="https://github.com/user-attachments/assets/ca626e41-c45c-4055-b077-f97f700af23f" />

**Run it** (on the Mac, against an inventory collected in the VM):
```bash
pip install pyyaml
python validate.py expected.yaml sample_output/inventory_now.json
```


**Experiment:** I started with changing the VM's memory from 4G to 6G and reran the script. The program detects the change (3,892 MB -> 5,898 MB). 

## Roadmap
- (COMPLETE) Phase 1: Inventory collection (Bash, jq)
- (COMPLETE) Phase 2: Comparing against expected config and expectation (Python)
- (COMPLETE) Phase 3: Stress test and log scanning (stress-ng, fio, dmesg)
- Phase 4: Rack scale checks over Redfish (DMTF mockup server)
- Phase 5: Fault injection and pass/fail report
=======
**2. Validate it** against the expected configuration:

```bash
python3 validate.py expected.yaml inventory.json
```

No VM? Try it on one of the saved inventories in `sample_output/` (needs Python and PyYAML):

```bash
python3 validate.py expected.yaml sample_output/inventory_6G.json
```

## What gets checked

The expected values live in `expected.yaml`, so you can change them to match your own machine.

| Check | Rule | Currently expected |
|---|---|---|
| CPU | Core count matches exactly | 1 core |
| Memory | Total is within the tolerance | 6,144 MB ± 10% |
| Disk | Enough disks of the minimum size | At least 1 disk of 20 GB or more |
| Network | Each required interface exists and is in the right state | `eth0` is `UP` |

## Experiment: catching a memory mismatch

I changed the VM's memory from 4G to 6G and reran the collection script. It detected the change (3,892 MB -> 5,898 MB).

With 6 GB as the expected configuration, the 6G inventory passes and the 4G one is caught:

![Validator output for the 4 GB VM: the memory check fails](docs/images/validate-fail.svg)

The 6G VM reports 5,898 MB rather than a full 6,144 MB, which is why the memory check has a tolerance.

## Project structure

```text
.
├── collect_inventory.sh   # Phase 1: gathers hardware info as JSON
├── validate.py            # Phase 2: compares inventory to expectations
├── expected.yaml          # The expected configuration
├── sample_output/         # Inventories saved from the lab VM
└── docs/images/           # Images used in this README
```

## Roadmap
>>>>>>> 8e911ca (Making the project nicer)

- [x] **Phase 1:** Inventory collection (Bash, jq)
- [x] **Phase 2:** Comparing against the expected configuration (Python)
- [ ] **Phase 3:** Stress test and log scanning (stress-ng, fio, dmesg)
- [ ] **Phase 4:** Rack-scale checks over Redfish (DMTF mockup server)
- [ ] **Phase 5:** Fault injection and pass/fail report
