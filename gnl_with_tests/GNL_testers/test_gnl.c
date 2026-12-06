#include <fcntl.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "get_next_line.h"

static void	drain_fd(int fd, const char *label)
{
	char	*line;
	int		i;

	i = 0;
	while ((line = get_next_line(fd)) != NULL)
	{
		printf("[%s] line %d: len=%zu | first=%d\n",
			label, i++, strlen(line), (unsigned char)line[0]);
		free(line);
	}
	printf("[%s] returned NULL (done)\n", label);
}

static void	write_file(const char *path, const char *content, size_t len)
{
	int		fd;
	ssize_t	w;
	size_t	off;

	fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
	if (fd < 0)
		return ;
	off = 0;
	while (off < len)
	{
		w = write(fd, content + off, len - off);
		if (w <= 0)
			break ;
		off += (size_t)w;
	}
	close(fd);
}

int	main(void)
{
	int		fd;
	char	*line;
	char	*big;

	/* 1. Invalid fd and edge files */
	line = get_next_line(-1);
	if (line)
		free(line);
	line = get_next_line(999);
	if (line)
		free(line);

	write_file("/tmp/gnl_empty.txt", "", 0);
	fd = open("/tmp/gnl_empty.txt", O_RDONLY);
	drain_fd(fd, "empty");
	close(fd);

	write_file("/tmp/gnl_no_nl.txt", "hello world", 11);
	fd = open("/tmp/gnl_no_nl.txt", O_RDONLY);
	drain_fd(fd, "no_newline_eof");
	close(fd);

	write_file("/tmp/gnl_newlines.txt", "\n\n\n", 3);
	fd = open("/tmp/gnl_newlines.txt", O_RDONLY);
	drain_fd(fd, "only_newlines");
	close(fd);

	/* 2. Long line across multiple buffer growths */
	big = malloc(200000);
	if (big)
	{
		memset(big, 'a', 199999);
		big[199999] = '\n';
		write_file("/tmp/gnl_long.txt", big, 200000);
		fd = open("/tmp/gnl_long.txt", O_RDONLY);
		drain_fd(fd, "long_line");
		close(fd);
		free(big);
	}

	/* 3. Closed fd mid-stream (simulates read() error after partial stash) */
	write_file("/tmp/gnl_mid.txt", "first line\nsecond line\n", 23);
	fd = open("/tmp/gnl_mid.txt", O_RDONLY);
	line = get_next_line(fd);
	if (line)
	{
		printf("[mid_close] got: %s", line);
		free(line);
	}
	close(fd);
	line = get_next_line(fd);
	if (line)
		free(line);

	return (0);
}