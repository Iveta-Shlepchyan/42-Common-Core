/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   get_next_line.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ahailu <ahailu@student.42roma.it>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/04 10:00:00 by ahailu            #+#    #+#             */
/*   Updated: 2026/12/04 11:04:28 by ahailu           ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "get_next_line.h"

char	*get_next_line(int fd)
{
	static t_gnl_source	source;
	t_gnl_line			line;
	int					status;

	if (source.fd != fd)
		gnl_reset(&source);
	source.fd = fd;
	if (fd < 0 || BUFFER_SIZE <= 0)
		return (NULL);
	line.data = NULL;
	line.len = 0;
	line.capacity = 0;
	status = gnl_collect(&source, &line);
	if (status >= 0 && line.data && !gnl_resize_line(&line, line.len + 1))
		status = -1;
	if (status <= 0 || source.pos == source.len)
		gnl_reset(&source);
	if (status < 0)
	{
		free(line.data);
		return (NULL);
	}
	return (line.data);
}
