/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   get_next_line_utils.c                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ishlepch <ishlepch@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/06 16:31:08 by ishlepch          #+#    #+#             */
/*   Updated: 2026/12/06 17:06:21 by ishlepch         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "get_next_line.h"

void	free_stash(t_stash *st)
{
	free(st->data);
	st->data = NULL;
	st->pos = 0;
	st->len = 0;
}

static int	read_to_stash(t_stash *st)
{
	ssize_t	bytes_read;
	size_t	size;

	size = BUFFER_SIZE;
	if (!st->data)
		st->data = malloc(size);
	if (!st->data)
		return (-1);
	bytes_read = read(st->fd, st->data, size);
	if (bytes_read <= 0)
		return ((int)bytes_read);
	st->pos = 0;
	st->len = (size_t)bytes_read;
	return (1);
}

int	grow_line(t_line *line, size_t cap)
{
	char	*new_data;
	size_t	i;

	if (line->cap == cap)
		return (1);
	new_data = malloc(cap);
	if (!new_data)
		return (0);
	i = 0;
	while (i < line->len)
	{
		new_data[i] = line->data[i];
		i++;
	}
	new_data[i] = '\0';
	free(line->data);
	line->data = new_data;
	line->cap = cap;
	return (1);
}

static int	append(t_line *line, const char *data, size_t add)
{
	size_t	end;
	size_t	cap;
	size_t	i;

	if (add > SIZE_MAX - line->len - 1)
		return (0);
	end = line->len + add;
	if (end + 1 > line->cap)
	{
		cap = end + 1;
		if (line->cap <= SIZE_MAX / 2 && line->cap * 2 > cap)
			cap = line->cap * 2;
		if (!grow_line(line, cap))
			return (0);
	}
	i = 0;
	while (i < add)
	{
		line->data[line->len + i] = data[i];
		i++;
	}
	line->len = end;
	line->data[end] = '\0';
	return (1);
}

int	gnl_collect(t_stash *st, t_line *line)
{
	size_t	start;
	int		outcome;

	while (1)
	{
		if (st->pos == st->len)
		{
			outcome = read_to_stash(st);
			if (outcome <= 0)
				return (outcome);
		}
		start = st->pos;
		while (st->pos < st->len && st->data[st->pos] != '\n')
			st->pos++;
		if (st->pos < st->len)
			st->pos++;
		if (!append(line, st->data + start, st->pos - start))
			return (-1);
		if (st->data[st->pos - 1] == '\n')
			return (1);
	}
}
