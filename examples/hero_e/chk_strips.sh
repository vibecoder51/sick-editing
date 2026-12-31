#!/bin/bash
# chk_strips.sh VIDEO TAG : 10 fps strips around every effect + 30 fps frame-by-frame around each hit
V=$1; T=$2; H=/path/to/work/heroE; S="nice -n 15 python3 -I $H/code/strip.py"
$S $V 0.0 4.0 10 $H/chk/${T}_a.jpg 108
$S $V 4.0 8.3 10 $H/chk/${T}_b.jpg 108
$S $V 8.3 12.7 10 $H/chk/${T}_c.jpg 108
$S $V 12.6 15.34 10 $H/chk/${T}_d.jpg 108
$S $V 1.0 1.40 30 $H/chk/${T}_hit.jpg 108
$S $V 1.80 2.15 30 $H/chk/${T}_land.jpg 108
$S $V 6.50 7.05 30 $H/chk/${T}_ret.jpg 108
$S $V 10.10 10.45 30 $H/chk/${T}_ding.jpg 108
$S $V 13.85 14.20 30 $H/chk/${T}_del.jpg 108
echo strips done
