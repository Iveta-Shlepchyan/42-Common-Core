/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   get_next_line.h                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ishlepch <ishlepch@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/06 16:31:18 by ishlepch          #+#    #+#             */
/*   Updated: 2026/12/06 16:52:47 by ishlepch         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef GET_NEXT_LINE_H
# define GET_NEXT_LINE_H

# include <stdint.h>
# include <stdlib.h>
# include <unistd.h>

# ifndef BUFFER_SIZE
#  define BUFFER_SIZE 42
# endif

typedef struct s_stash
{
	char	*data;
	size_t	len;
	size_t	pos;
	int		fd;
}	t_stash;

typedef struct s_line
{
	char	*data;
	size_t	len;
	size_t	cap;
}	t_line;

char	*get_next_line(int fd);
void	free_stash(t_stash *source);
int		grow_line(t_line *line, size_t cap);
int		gnl_collect(t_stash *source, t_line *line);

#endif
