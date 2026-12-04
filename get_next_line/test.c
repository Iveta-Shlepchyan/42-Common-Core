#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "get_next_line.h"

int	main(void)
{
	int		fd[2];
	char	*line;

	if (pipe(fd) == -1)
		return (1);

	/* Only 4 bytes available, BUFFER_SIZE is 10 */
	write(fd[1], "abc\n", 4);

	line = get_next_line(fd[0]);
	if (!line || strcmp(line, "abc\n") != 0)
	{
		printf("FAIL: first read\n");
		free(line);
		return (1);
	}
	printf("PASS: short read (4 bytes instead of 10)\n");
	free(line);

	/* Write another line after the first call */
	write(fd[1], "de\n", 3);
	close(fd[1]);

	line = get_next_line(fd[0]);
	if (!line || strcmp(line, "de\n") != 0)
	{
		printf("FAIL: second read\n");
		free(line);
		close(fd[0]);
		return (1);
	}
	printf("PASS: reading after a short read\n");
	free(line);

	line = get_next_line(fd[0]);
	if (line)
	{
		printf("FAIL: expected NULL at EOF\n");
		free(line);
		close(fd[0]);
		return (1);
	}
	printf("PASS: EOF\n");
	close(fd[0]);
	return (0);
}