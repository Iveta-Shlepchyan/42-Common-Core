
#!/bin/bash

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

run_test()
{
    name=$1
    expected=$2
    input=$3
    shift 3

    result=$(printf '%s' "$input" | ./checker "$@" 2>&1)

    echo -n "$name: "
    if [ "$result" = "$expected" ]; then
        echo -e "${GREEN}OK${NC}"
    else
        echo -e "${RED}KO${NC} (expected: $expected, got: $result)"
    fi
}

echo -n "no arguments: "
result=$(./checker 2>&1)
if [ -z "$result" ]; then
    echo -e "${GREEN}OK${NC}"
else
    echo -e "${RED}KO${NC} (got: $result)"
fi

echo ""
echo "========== VALID OPERATIONS =========="

run_test "sa sorts two numbers" "OK" "sa" 2 1
run_test "sa keeps unsorted" "KO" "sa" 1 2
run_test "pb then pa" "OK" "pb
pa" 1 2 3
run_test "ra then rra" "OK" "ra
rra" 1 2 3
run_test "rb then rrb" "OK" "rb
rrb" 1 2 3
run_test "ss" "OK" "ss" 2 1
run_test "rr" "OK" "rr
rra
rrb" 1 2 3
run_test "rrr" "OK" "rrr
ra
rb" 1 2 3

echo ""
echo "========== INVALID OPERATIONS =========="

run_test "unknown operation" "Error" "hello" 1 2 3
run_test "invalid operation" "Error" "sa
xx" 1 2 3
run_test "empty operation" "Error" "
" 1 2 3

echo ""
echo "========== INVALID ARGUMENTS =========="

run_test "duplicate numbers" "Error" "" 1 1 2
run_test "non-numeric argument" "Error" "" 1 abc 2
run_test "integer overflow" "Error" "" 2147483648
run_test "integer underflow" "Error" "" -2147483649
run_test "empty argument" "Error" "" "" 1
run_test "whitespace argument" "Error" "" "  " 1
run_test "whitespace in middle" "Error" "" 1 "  " 2

echo ""
echo "========== EDGE CASES =========="

run_test "already sorted" "OK" "" 1 2 3 4 5
run_test "one number" "OK" "" 42
run_test "two sorted numbers" "OK" "" 1 2
run_test "two unsorted numbers" "KO" "" 2 1
