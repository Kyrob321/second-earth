#!/bin/zsh
# usage: render_all.sh width samples [beats...]  (one Blender at a time: 8 GB Mac)
cd "$(dirname $0)/.."; W=$1; N=$2; shift 2; BS=($@); (( $#BS )) || BS=(1 2 3)
for b in $BS; do /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/scene.py -- $b $W $N > renders/log$b.txt 2>&1; grep -E "RENDER OK|Error|line [0-9]+, in <mod" renders/log$b.txt | sort -u | tail -4; done
P=(); for b in $BS; do P+=(-i renders/beat$b.png); done
ffmpeg -v error -y $P -filter_complex vstack=$#BS renders/_sheet.png 
