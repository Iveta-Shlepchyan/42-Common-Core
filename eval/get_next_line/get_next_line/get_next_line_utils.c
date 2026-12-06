/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   get_next_line_utils.c                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ahailu <ahailu@student.42roma.it>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/04 10:00:00 by ahailu            #+#    #+#             */
/*   Updated: 2026/12/04 11:04:28 by ahailu           ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "get_next_line.h"

void	gnl_reset(t_gnl_source *source)
{
	free(source->data);
	source->data = NULL;
	source->pos = 0;
	source->len = 0;
}

static int	refill(t_gnl_source *source)
{
	ssize_t	count;
	size_t	size;

	size = BUFFER_SIZE;
	if (!source->data)
		source->data = malloc(size);
	if (!source->data)
		return (-1);
	count = read(source->fd, source->data, size);
	if (count <= 0)
		return ((int)count);
	source->pos = 0;
	source->len = (size_t)count;
	return (1);
}

int	gnl_resize_line(t_gnl_line *line, size_t capacity)
{
	char	*grown;
	size_t	i;

	if (line->capacity == capacity)
		return (1);
	grown = malloc(capacity);
	if (!grown)
		return (0);
	i = 0;
	while (i < line->len)
	{
		grown[i] = line->data[i];
		i++;
	}
	grown[i] = '\0';
	free(line->data);
	line->data = grown;
	line->capacity = capacity;
	return (1);
}

static int	append(t_gnl_line *line, const char *data, size_t count)
{
	size_t	end;
	size_t	capacity;
	size_t	i;

	if (count > SIZE_MAX - line->len - 1)
		return (0);
	end = line->len + count;
	if (end + 1 > line->capacity)
	{
		capacity = end + 1;
		if (line->capacity <= SIZE_MAX / 2 && line->capacity * 2 > capacity)
			capacity = line->capacity * 2;
		if (!gnl_resize_line(line, capacity))
			return (0);
	}
	i = 0;
	while (i < count)
	{
		line->data[line->len + i] = data[i];
		i++;
	}
	line->len = end;
	line->data[end] = '\0';
	return (1);
}

int	gnl_collect(t_gnl_source *source, t_gnl_line *line)
{
	size_t	start;
	int		status;

	while (1)
	{
		if (source->pos == source->len)
		{
			status = refill(source);
			if (status <= 0)
				return (status);
		}
		start = source->pos;
		while (source->pos < source->len
			&& source->data[source->pos] != '\n')
			source->pos++;
		if (source->pos < source->len)
			source->pos++;
		if (!append(line, source->data + start, source->pos - start))
			return (-1);
		if (source->data[source->pos - 1] == '\n')
			return (1);
	}
}
