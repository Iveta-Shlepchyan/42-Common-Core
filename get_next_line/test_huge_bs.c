#include <fcntl.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "get_next_line.h"

int	main(void)
{
	int		fd;
	char	*line;

	fd = open("/tmp/gnl_huge_test.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
	if (fd < 0)
		return (1);
	write(fd, "first\nsecond", 12);
	close(fd);

	fd = open("/tmp/gnl_huge_test.txt", O_RDONLY);
	if (fd < 0)
		return (1);

	line = get_next_line(fd);
	if (line)
	{
		printf("line 1: [%s]\n", line);
		free(line);
	}
	else
		printf("line 1: NULL\n");

	line = get_next_line(fd);
	if (line)
	{
		printf("line 2: [%s]\n", line);
		free(line);
	}
	else
		printf("line 2: NULL\n");

	line = get_next_line(fd);
	if (line)
		free(line);

	close(fd);
	return (0);
}