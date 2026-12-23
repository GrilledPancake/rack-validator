# Rack Validator

The Mini Rack Validator Project is a small self learning project that mimics rack level server testing. It aims to:

- Collect hardware inventory. 
- Checks it against the expected configuration. 
- Stress test it. 
- Reports pass/fail, and a statistical visual on how off the reports are. 

## Phase 1: Inventory collection (done)
'collect_inventory.sh' gathers the information about the CPU, memory, disk, network and the BIOS from a Linux machine. It saves the results as JSON. 

To run it (Ubuntu VM via Multipass):

'''bash
sudo apt install -y jq dmidecode
sudo bash collect_inventory.sh inventory.json
'''

**Experiment:** I started with changing the VM's memory from 4G to 6G and reran the script. The program detects the change (3,892 MB -> 5,898 MB). 

## Roadmap
- (COMPLETE) Phase 1: Inventory collection (Bash, jq)
- Phase 2: Comparing against expected config and expectation (Python)
- Phase 3: Stress test and log scanning (stress-ng, fio, dmesg)
- Phase 4: Rack scale checks over Redfish (DMTF mockup server)
- Phase 5: Fault injection and pass/fail report

