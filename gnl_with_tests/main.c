#include <fcntl.h>
#include <string.h>
#include <stdio.h>
#include "get_next_line.h"

/* usage: ./gnl <file> [mode]
   mode "all"   (default): read to EOF, then call 3 more times (must stay NULL)
   mode "early": read only 1 line then stop (static stash stays allocated)
   file "-" = stdin, file "BAD" = fd -1, file "DIR" = a directory (read fails) */
int	main(int ac, char **av)
{
	int		fd;
	char	*line;
	int		i;

	if (ac < 2)
		return (1);
	if (!strcmp(av[1], "-"))
		fd = 0;
	else if (!strcmp(av[1], "BAD"))
		fd = -1;
	else if (!strcmp(av[1], "DIR"))
		fd = open(".", O_RDONLY);
	else
		fd = open(av[1], O_RDONLY);
	if (ac > 2 && !strcmp(av[2], "early"))
	{
		line = get_next_line(fd);
		if (line)
			write(1, line, strlen(line));
		free(line);
		return (0);
	}
	while ((line = get_next_line(fd)))
	{
		write(1, line, strlen(line));
		free(line);
	}
	for (i = 0; i < 3; i++)
		if (get_next_line(fd))
			return (2);
	if (fd > 2)
		close(fd);
	return (0);
}
