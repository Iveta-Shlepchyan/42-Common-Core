*This project has been created as part of the 42 curriculum by ahailu, ishlepch.*

# push_swap

## Description

`push_swap` sorts a list of unique integers using two stacks and a limited set of moves. The numbers start in stack A in the order they were given, and stack B starts empty. The program prints the moves needed to leave A in ascending order, with the smallest number on top and B empty.

The challenge is to choose a short sequence of moves. We compare three approaches and use the amount of disorder in the input to decide which one to run by default.

## Instructions

Run `make` in the project directory to build Libft and the `push_swap` executable.

```sh
make
./push_swap 12 -5 7
./push_swap "12 -5 7"
./push_swap --bench 8 3 10 -2 4 6
```

Put options before the numbers. You can pass numbers as separate arguments or in a quoted, space-separated list. Use `--simple`, `--medium`, or `--complex` to choose a strategy, or `--adaptive` to select the default explicitly.

The program prints one move per line to stdout. For an unsorted input, `--bench` writes the initial disorder, strategy, total move count, and count for each operation to stderr. Duplicate values, malformed integers, and values outside the `int` range are rejected.

To verify the result with the 42 checker, give it the same numbers and pipe in the moves:

```sh
make bonus
./push_swap 8 3 10 -2 4 6 | ./checker_linux 8 3 10 -2 4 6
```

The checker should print `OK`. Use `make clean` to remove object files, `make fclean` to also remove the executable and library, or `make re` to rebuild.

## Algorithms

We count disorder before making any moves. A pair is out of order if the earlier value is larger than the later one. Disorder is the number of out-of-order pairs divided by the total number of pairs. For example, in `12 -5 7`, two out of three pairs are out of order, so the disorder is 66.67%.

| Strategy | How it works |
| --- | --- |
| **Simple** | Take the top of A and rotate B by the shorter route to insert the value into its position in circular descending order. After moving all values to B, align its maximum at the top and push the values back to A. Each insertion can take a linear number of rotations, so the move bound is O(n²). |
| **Medium** | Give each value a rank and use a sliding window of nearby ranks to move values to B. Rotate lower ranks toward the bottom, then return the largest remaining rank first. Grouping nearby ranks reduces moves in practice. The implementation uses 2, 5, or 11 chunks depending on the input size. An O(n√n) worst-case move bound for this version still needs to be established. |
| **Complex** | Run binary LSD radix sort on the ranks. For each bit, push zeros to B, rotate ones in A, then return the zeros. Both groups keep their relative order. There are O(log n) bits and at most O(n) moves per bit, for O(n log n) moves. |

Adaptive uses Simple below 20% disorder, Medium from 20% up to 50%, and Complex at 50% or above. The thresholds follow the subject. Simple gives us an insertion baseline for low disorder, Medium groups nearby ranks in the middle range, and radix gives a predictable move count for high disorder. All strategies share a small sort for up to five numbers. The linked stacks use O(n) storage.

## Contributions

We worked together by building two versions, comparing their behavior, and choosing the code for our shared submission.

- **ishlepch** developed the implementation we chose as our base and tested both versions.
- **ahailu** developed the comparison version, reviewed and benchmarked the shared implementation, and prepared the submission README.

## Resources

- The 42 `push_swap` v1.2 subject defines the allowed moves, strategy requirements, and benchmarks.
- For pointers and the linked stack representation, see [W3Schools C Pointers](https://www.w3schools.com/c/c_pointers.php) and [C Structures](https://www.w3schools.com/c/c_structs.php).
- For a worked example of stable bit or digit passes, see [NIST’s radix sort reference](https://xlinux.nist.gov/dads/HTML/radixsort.html).
- For style checks, see [42 Norminette](https://github.com/42School/norminette).

We used AI to understand pointers, linked lists, and sorting techniques. It also helped with the comparison implementation, code review, testing, and documentation.
