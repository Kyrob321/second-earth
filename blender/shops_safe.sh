#!/bin/zsh
# Render some shops: ./shops_safe.sh <out folder> [shop numbers]. Stops Blender if it passes 1.8 GB, pushes the Mac 1.5 GB further into swap, or runs over 100 s
D=${0:A:h}; [ -f $D/shops.py ] || D=/Users/kyleroberts/Claude/second-earth/blender; O=$1; shift; L=$(mktemp)
sw(){ sysctl -n vm.swapusage | sed 's/.*used = \([0-9]*\).*/\1/'; }; s0=$(sw)
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python $D/shops.py -- $O $@ > $L 2>&1 &
b=$!; mx=0; ms=0; e=$((SECONDS+100))
while kill -0 $b 2>/dev/null; do sleep .5; r=$(ps -o rss= -p $b); r=${r:-0}; d=$(( $(sw)-s0 )); ((r>mx)) && mx=$r; ((d>ms)) && ms=$d
 if ((r>1800000||d>1500)); then kill -9 $b; echo "STOPPED: $((r/1024)) MB, swap +$d MB"; break; fi; if ((SECONDS>e)); then kill -9 $b; echo "STOPPED at 100 s"; break; fi; done
echo "peak $((mx/1024)) MB, swap +$ms MB"; grep "SHOP\|Error\|too many" $L; rm $L
