# Every step of the drawing, against backlog2a.html in the folder above the sources, or in the folder named.
cd "$(dirname "$0")"; D=$(cd "${1:-../..}" && pwd); R=$(mktemp -d)
PW="uv run --no-project --with playwright --with pillow python"
for n in 1 2 3 4 5 6; do $PW try.py $n $D > $R/try-$n.txt 2>&1 & $PW try5.py $n $D > $R/now-$n.txt 2>&1 & done; $PW try5.py 7 $D > $R/now-7.txt 2>&1 & wait
for n in 1 2 3 4 5 6 7 8; do $PW try7.py $n $D > $R/back-$n.txt 2>&1 & done; wait
echo "ok: $(cat $R/*.txt | grep -c '^ok')"; grep -E "^FAIL|Error|line [0-9]+, in" $R/*.txt | sed "s|$R/||" | cut -c1-260
echo "Full output: $R"
