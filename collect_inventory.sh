#!/usr/bin/env bash

# Collects basic hardware and OS info from the Linux 
# machine and saves it as JSON. 

set -euo pipefail # stop on errors, unset variables and failed pipes

OUT="${1:-inventory_$(hostname)_$(date +%Y%m%d_%H%M%S).json}"

# Identifying the system

HOST=$(hostname)
TIMESTAMP=$(date -Iseconds)
OS=$(. /etc/os-release && echo "$PRETTY_NAME")
KERNEL=$(uname -r)

# CPU check. 

# Ex output: Model name: Intel(R) Xeon(R) ..., followed with
# some other value names and such. 

CPU_MODEL=$(lscpu | awk -F: '/^Model name/ {gsub(/^[ \t]+/, "", $2); print $2; exit}')
CPU=${CPU_MODEL:-unknown}
CPU_COUNT=$(nproc)

# Memory check in MB

# Ex output: Mem: row; col 2 is total memory

MEM_TOTAL_MB=$(free -m | awk '/^Mem:/ {print $2}')

# Firmware check. Board info from SMBIOS

# SMBIOS = System Management Basic Input/Output System. 
# BIOS wakes up hardware when you hit the power button and checks that the
# core systems are working. 

dmi() { dmidecode -s "$1" 2>/dev/null | head -n1 || true; }
if [ "$EUID" -eq 0 ] && command -v dmidecode >/dev/null 2>&1; then 
    SYS_VENDOR=$(dmi system-manufacturer)
    SYS_PRODUCT=$(dmi system-product-name)
    BIOS_VERSION=$(dmi bios-version)

fi 
    SYS_VENDOR=${SYS_VENDOR:-unknown}
    SYS_PRODUCT=${SYS_PRODUCT:-unknown}
    BIOS_VERSION=${BIOS_VERSION:-unknown}

# Disks and network card check. Finds what types it has, and outputs as JSON. 

DISKS=$(lsblk -J -d -e 7 -o NAME,SIZE,TYPE,MODEL | jq '.blockdevices')

NICS=$(ip -j link show | jq '[.[] | select(.ifname != "lo") | 
{name: .ifname, mac:.address, state: .operstate}]')

# Combining all of the reports into one JSON file. 

jq -n \
  --arg hostname "$HOST" \
  --arg collected_at "$TIMESTAMP" \
  --arg os "$OS" \
  --arg kernel "$KERNEL" \
  --arg vendor "$SYS_VENDOR" \
  --arg product "$SYS_PRODUCT" \
  --arg bios "$BIOS_VERSION" \
  --arg cpu_model "$CPU_MODEL" \
  --argjson cpu_count "$CPU_COUNT" \
  --argjson mem_total_mb "$MEM_TOTAL_MB" \
  --argjson disks "$DISKS" \
  --argjson nics "$NICS" \
  '{
     hostname: $hostname,
     collected_at: $collected_at,
     os: $os,
     kernel: $kernel,
     system: {vendor: $vendor, product: $product, bios_version: $bios},
     cpu: {model: $cpu_model, count: $cpu_count},
     memory: {total_mb: $mem_total_mb},
     disks: $disks,
     nics: $nics
   }' > "$OUT"

echo "Saved inventory to $OUT"
jq . "$OUT"

