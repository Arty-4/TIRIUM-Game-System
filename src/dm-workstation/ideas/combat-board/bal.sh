cd /home/claude/cb
for j in "$@"; do timeout 560 python3 t46.py ${N:-16} $j > /tmp/bal_${j//,/_}.txt 2>&1 & done; wait
for j in "$@"; do grep -o "| [0-9.]* [0-9/]* .*unfinished [0-9]*\|rounds [0-9.]*\|bad .*\|^\[.*" /tmp/bal_${j//,/_}.txt | grep -v "proxy" | tr '\n' ' '|cut -c1-900; echo; done
