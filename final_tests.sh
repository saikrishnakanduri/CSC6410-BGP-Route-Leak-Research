#!/bin/bash

# Collect live FRRouting evidence from the isolated lab.
# ASPA is evaluated separately using an offline model.

sudo -v || exit 1

date
echo "===== LIVE OTC TEST ====="

for node in p2 r2 c1
do
    echo "===== Router $node ====="
    sudo docker exec bgp-$node vtysh -d bgpd \
        -c "show bgp ipv6 unicast" \
        > results/S1_${node}_full.txt 2>&1

    grep -E 'fd00:6410:|Displayed' \
        results/S1_${node}_full.txt
done

echo "===== IPV6 REACHABILITY ====="

for test in p2:12:16 r2:14:18 c1:16:11
do
    IFS=: read -r node src dst <<< "$test"

    echo "Router $node to AS650$dst"

    sudo docker exec bgp-$node ping -6 \
        -I fd00:6410:$src::1 \
        -c 3 -W 2 fd00:6410:$dst::1 \
        2>&1
done | tee results/reachability.txt

echo "===== SAVE ROUTER CONFIGURATIONS ====="

for node in p1 p2 r1 r2 leaker c1 c2 c3
do
    sudo docker exec bgp-$node vtysh \
        -c "show running-config" \
        > configs/$node.txt 2>&1
done

echo "===== ASPA OFFLINE MODEL ====="

python3 aspa_model.py | tee results/aspa_summary.txt

date
echo "===== TEST FILES ====="
ls -lh results configs
