#!/bin/sh
# Usage:  ./run_edge_tests.sh            (mandatory)
#         ./run_edge_tests.sh bonus      (bonus)
# Run it from the folder that contains your sources and gnl_edge_tester.c

MODE=$1
FLAGS="-g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer"

for BS in -1 0 1 2 3 7 42 4096 10000000
do
	if [ "$MODE" = "bonus" ]
	then
		cc $FLAGS -D BUFFER_SIZE=$BS -D BONUS \
			get_next_line_bonus.c get_next_line_utils_bonus.c \
			gnl_edge_tester.c -o gnl_edge || exit 1
	else
		cc $FLAGS -D BUFFER_SIZE=$BS \
			get_next_line.c get_next_line_utils.c \
			gnl_edge_tester.c -o gnl_edge || exit 1
	fi
	./gnl_edge
	echo
done
rm -f gnl_edge
