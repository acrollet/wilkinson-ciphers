#!/bin/zsh
# usage: run_linemodel.sh <pdf> <first> <last> <out.tsv>
pdf=$1; a=$2; b=$3; out=$4
n=6; span=$(( (b - a + n) / n ))
pids=()
for j in 0 1 2 3 4 5; do
  s=$(( a + j * span )); e=$(( s + span - 1 )); [ $e -gt $b ] && e=$b
  [ $s -gt $b ] && continue
  "$(cd "$(dirname "$0")" && pwd)/linemodel" $pdf $s $e > $out.part$j 2>/dev/null &
done
wait
cat $out.part? > $out; rm -f $out.part?
