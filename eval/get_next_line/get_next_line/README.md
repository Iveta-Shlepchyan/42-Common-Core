*This project has been created as part of the 42 curriculum by ahailu.*

# Get Next Line

## Description

`get_next_line(int fd)` reads one line of text from a file descriptor. Repeated calls on the same descriptor let you read from a file, standard input, or a pipe one line at a time.

Each returned string includes its terminating `\n` when the input contains one. The final line still gets returned if the input ends without a newline. The function returns `NULL` at end of input or on error. The caller must `free()` each returned line.

## Instructions

From the project directory, compile the two source files with a C compiler.

```sh
cc -Wall -Wextra -Werror -c get_next_line.c get_next_line_utils.c
```

Include `get_next_line.h` in your program and link both source files or the resulting object files. The default `BUFFER_SIZE` is `42` bytes. Set `-D BUFFER_SIZE=n` at compile time to use a different read size.

To try it with standard input, save this example as `demo.c` in the project directory.

```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include "get_next_line.h"

int main(void)
{
    char *line;

    while ((line = get_next_line(STDIN_FILENO)) != NULL)
    {
        fputs(line, stdout);
        free(line);
    }
    return 0;
}
```

```sh
cc -Wall -Wextra -Werror -D BUFFER_SIZE=8 \
    demo.c get_next_line.c get_next_line_utils.c -o demo
printf 'first\nsecond' | ./demo
```

The demo prints `first` and `second` on separate lines. The final line has no trailing newline because the input ends after `second`.

## Algorithm

1. A local `static` structure keeps the current descriptor, the read buffer, and the position of its next unread byte. The structure persists between calls.
2. The function scans any buffered bytes up to the next newline and appends that segment to the current line. When the buffer runs out before a newline, `read()` fills it again with up to `BUFFER_SIZE` bytes.
3. When a newline is found, the function returns the completed string. Bytes that follow the newline stay in the buffer for the next call.
4. At end of input, the function frees the read buffer and returns any unfinished line. If no bytes were collected, it returns `NULL`. A read or allocation failure frees the buffer and any partial line before returning `NULL`.

Keeping the unread position lets each call resume where the previous one stopped and avoids rescanning or copying input past the newline. A heap-allocated read buffer avoids putting a potentially large `BUFFER_SIZE` on the stack. For lines that span several reads, the output buffer usually doubles when it needs more capacity. That keeps the total work spent copying a long line proportional to its length.

## Resources

- Apple manual for file descriptors, reads, and return values. [`read(2)`](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/read.2.html)
- Apple manual for allocating and freeing memory. [`malloc(3)` and `free(3)`](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/malloc.3.html)
- 42's tool for checking C code against the Norm. [Norminette](https://github.com/42School/norminette)

### AI use

I used AI to learn how file descriptors and `read()` work, how a `static` variable retains state between function calls, and when to free dynamically allocated memory. I also used AI to test my implementation for edge cases, memory leaks, and Norm compliance, and to review this README.