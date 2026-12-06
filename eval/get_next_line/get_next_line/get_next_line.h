/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   get_next_line.h                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ahailu <ahailu@student.42roma.it>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/04 10:00:00 by ahailu            #+#    #+#             */
/*   Updated: 2026/12/04 11:04:28 by ahailu           ###   ########.fr       */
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

typedef struct s_gnl_source
{
	char	*data;
	size_t	pos;
	size_t	len;
	int		fd;
}	t_gnl_source;

typedef struct s_gnl_line
{
	char	*data;
	size_t	len;
	size_t	capacity;
}	t_gnl_line;

char	*get_next_line(int fd);
void	gnl_reset(t_gnl_source *source);
int		gnl_resize_line(t_gnl_line *line, size_t capacity);
int		gnl_collect(t_gnl_source *source, t_gnl_line *line);

#endif
