*This project has been created as part of the 42 curriculum by ishlepch.*

# get_next_line

## Description

The goal of the project is to rewrite get_next_line to learn about static variables, file descriptors, and dynamic memory management.

get_next_line is a C function that reads a file descriptor and returns its content one line at a time, each time it is called. The project also includes a bonus version that can handle multiple file descriptors at the same time, allowing lines to be read from different files without mixing their contents.

All code in this repository follows the 42 Norm.

### Function Prototype
```c
char *get_next_line(int fd);
```

- Returns the next line, including the terminating `\n` if one is present.
- Returns `NULL` when there is nothing left to read or when an error occurs.
- Works with files, standard input, and other readable file descriptors.
- The read buffer size can be changed at compilation using `-D BUFFER_SIZE=n`.


## Instructions

### Requirements

- A C compiler, such as `cc`, GCC or Clang.
- Standard C libraries, including `<stdlib.h>` and `<unistd.h>`.
- A valid file descriptor to read from.

### Compilation

Compile the mandatory part together with your own `main.c`:

```bash
cc -Wall -Wextra -Werror -D BUFFER_SIZE=42 \
get_next_line.c get_next_line_utils.c main.c -o gnl
```

Compile the bonus part:

```bash
cc -Wall -Wextra -Werror -D BUFFER_SIZE=42 \
get_next_line_bonus.c get_next_line_utils_bonus.c main.c -o gnl_bonus
```

If `BUFFER_SIZE` is not specified during compilation, the header uses `42` as the default value.

### Usage

Include the header in your C file:

```c
#include "get_next_line.h"
```

For example:

```c
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include "get_next_line.h"

int main(void)
{
    int     fd;
    char    *line;

    fd = open("file.txt", O_RDONLY);
    if (fd < 0)
        return (1);
    line = get_next_line(fd);
    while (line)
    {
        printf("%s", line);
        free(line);
        line = get_next_line(fd);
    }
    close(fd);
    return (0);
}
```

The returned line is dynamically allocated, so the caller is responsible for freeing it after use.

## Algorithm

### Overview

The main challenge of this project is that `read()` does not read data according to line boundaries. It reads a fixed number of bytes (`BUFFER_SIZE`), which means a single read can contain part of a line, exactly one line, or several lines.

To handle this,**static stash** was used to keep the data that has been read but not yet returned. This allows the function to preserve the remaining content between calls.

### Step by Step

1. **Persistent storage (the stash).**

   A static `char *stash` stores the data that has been read but has not yet been returned. Since it is static, its content is preserved between function calls.

2. **Check the stash first.**

   Before performing another read, the function checks whether the stash already contains a newline. If it does, there is no need to read more data, and the next line can be extracted directly.

3. **Read loop.**

   If there is no complete line in the stash, the function reads `BUFFER_SIZE` bytes into a temporary buffer. The buffer is null-terminated and its contents are appended to the stash.

   The loop continues until a newline is found in the newly read data or `read()` reaches the end of the file.

4. **Extract the line.**

   `copy_till` allocates and returns a copy of the stash, stopping at the first newline and including it when present.

   If the file ends without a trailing newline, the remaining content is returned as the last line.

5. **Clean the stash.**

   After extracting the line, `clean_stash` moves the remaining content (everything after the returned newline) to the beginning of the stash.

   This ensures that the next call starts with the correct leftover data instead of reading it again.

6. **End of file and errors.**

   When `read()` returns 0 and the stash is empty, or when an error occurs during reading or memory allocation, the stash is freed and set to `NULL`. The function then returns `NULL`.

### Technical Choices and Justification

**Growing stash with tracked length and capacity.**

Instead of allocating a new string every time data is appended, dynamically growing stash was used with a tracked length (`len`) and capacity (`cap`).

When the stash becomes full, its capacity is doubled to make room for more data.

This approach has two main advantages:

- Appending data is amortized O(1) per byte, since reallocations do not happen on every read.
- The current length is already available, so there is no need to repeatedly calculate it using `ft_strlen()`.

Repeatedly measuring or joining the entire stash after every read could lead to quadratic complexity, especially when reading a very long line with a small `BUFFER_SIZE`.

**Searching for newlines only in the newly read buffer.**

The function checks for a newline in the newly read buffer rather than scanning the entire stash after every read.

Since the buffer contains at most `BUFFER_SIZE` bytes, this avoids unnecessary repeated scans of previously stored data. The stash is checked at the beginning of each call to handle any leftover newline.


One trade-off is that `clean_stash` shifts the remaining bytes to the beginning of the stash after extracting a line. This requires copying the leftover content, but keeps the implementation simple and avoids maintaining additional pointers.

### Bonus: Multiple File Descriptors

The bonus part extends the function to handle multiple file descriptors simultaneously.

Instead of using a single static stash, I used a single static array of structures:

```c
typedef struct s_stash
{
    char    *str;
    size_t  cap;
    size_t  len;
}   t_stash;
```

Each element stores the stash, capacity and length associated with one file descriptor.

The array is indexed using the file descriptor, so each descriptor has its own independent storage. This allows calls to `get_next_line()` to be alternated between different files without mixing their contents.

The array is zero-initialized, meaning every file descriptor starts with an empty stash. Memory is allocated when needed.

File descriptors outside the valid range (`0 <= fd < OPEN_MAX`) are rejected.

## Resources
- [Tripouille gnlTester](https://github.com/Tripouille/gnlTester),
- [GeeksforGeeks – Static Variables in C](https://www.geeksforgeeks.org/c/static-variables-in-c/),
- [Codequoi – File descriptors in C](https://www.codequoi.com/en/handling-a-file-by-its-descriptor-in-c/).

The function was tested with different `BUFFER_SIZE` values and different types of input, including empty files, files without a trailing newline, very long lines, standard input and multiple file descriptors.

## AI Usage

AI was used as a learning tool during development. Specifically, it was used to clarify concepts related to static variables, file descriptors, dynamic memory allocation and memory management. It was also used to discuss possible improvements to code readability and efficiency, particularly when handling large inputs and small `BUFFER_SIZE` values.

The implementation and its overall logic were developed by me, with AI helping me understand concepts and review possible improvements.