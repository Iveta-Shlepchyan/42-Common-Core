#!/bin/bash
# Usage: ./run_tests.sh   (run inside the folder with your .c/.h files + main.c)
cd "$(dirname "$0")"
mkdir -p files out
printf ""                              > files/empty.txt
printf "\n"                            > files/one_nl.txt
printf "\n\n\n\n"                      > files/only_nl.txt
printf "no newline at end"             > files/no_nl.txt
printf "line1\nline2\nline3\n"         > files/normal.txt
printf "line1\nline2\nlast no nl"      > files/last_no_nl.txt
printf "a\n\nb\n\n\nc"                 > files/blank_mid.txt
head -c 200000 /dev/zero | tr '\0' 'x' > files/long_line.txt
printf "\n" >> files/long_line.txt
seq 1 20000                            > files/many_lines.txt
head -c 3000000 /dev/zero | tr '\0' 'y' > files/huge_no_nl.txt

VG=${VG-"valgrind -q --leak-check=full --show-leak-kinds=all --track-origins=yes --error-exitcode=42"}
XF=${XF:-}
FAIL=0
for BS in 1 2 3 5 42 1000 9999 10000000; do
  gcc -Wall -Wextra -Werror $XF -D BUFFER_SIZE=$BS get_next_line.c get_next_line_utils.c main.c -o gnl_$BS || { echo "COMPILE FAIL BS=$BS"; exit 1; }
  for f in files/*.txt; do
    # skip the quadratic-heavy combos so the suite finishes
    if [ $BS -le 2 ] && [[ $f == *huge* || $f == *long_line* ]]; then continue; fi
    $VG ./gnl_$BS $f > out/res.txt 2> out/vg.txt; rc=$?
    if [ $rc -ne 0 ] || ! cmp -s out/res.txt $f; then
      echo "KO  BS=$BS $f (rc=$rc)"; head -5 out/vg.txt; FAIL=1
    else echo "OK  BS=$BS $f"; fi
  done
  # stdin
  cat files/normal.txt | $VG ./gnl_$BS - > out/res.txt 2> out/vg.txt; rc=$?
  { [ $rc -eq 0 ] && cmp -s out/res.txt files/normal.txt; } && echo "OK  BS=$BS stdin" || { echo "KO  BS=$BS stdin"; FAIL=1; }
  # invalid fd / directory: must return NULL, no crash, no output
  for t in BAD DIR; do
    $VG ./gnl_$BS $t > out/res.txt 2> out/vg.txt; rc=$?
    { [ $rc -eq 0 ] && [ ! -s out/res.txt ]; } && echo "OK  BS=$BS $t" || { echo "KO  BS=$BS $t (rc=$rc)"; FAIL=1; }
  done
  # early stop: only 'still reachable' is acceptable (static), no definite/indirect/possible leaks
  $VG ./gnl_$BS files/many_lines.txt early > /dev/null 2> out/vg.txt
  grep -Eq "definitely lost|indirectly lost|possibly lost|Invalid" out/vg.txt && { echo "KO  BS=$BS early-stop"; FAIL=1; } || echo "OK  BS=$BS early-stop"
done

# BUFFER_SIZE 0 and -1: must return NULL immediately, nothing printed, clean valgrind
for BS in 0 -1; do
  gcc -Wall -Wextra -Werror $XF -D BUFFER_SIZE=$BS get_next_line.c get_next_line_utils.c main.c -o gnl_neg 2>out/cc.txt || { echo "COMPILE FAIL BS=$BS"; cat out/cc.txt; FAIL=1; continue; }
  $VG ./gnl_neg files/normal.txt > out/res.txt 2> out/vg.txt; rc=$?
  { [ $rc -eq 0 ] && [ ! -s out/res.txt ]; } && echo "OK  BS=$BS -> NULL" || { echo "KO  BS=$BS (rc=$rc)"; FAIL=1; }
done

# malloc failure not tested here (needs a malloc wrapper) - see README note
rm -f gnl_*
[ $FAIL -eq 0 ] && echo "=== ALL PASSED ===" || echo "=== SOME FAILED ==="
