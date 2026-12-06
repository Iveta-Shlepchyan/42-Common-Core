/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   get_next_line.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ishlepch <ishlepch@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/06 16:31:15 by ishlepch          #+#    #+#             */
/*   Updated: 2026/12/06 16:52:47 by ishlepch         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "get_next_line.h"

char	*get_next_line(int fd)
{
	static t_stash	stash;
	t_line			line;
	int				status;

	if (stash.fd != fd)
		free_stash(&stash);
	stash.fd = fd;
	if (fd < 0 || BUFFER_SIZE <= 0)
		return (NULL);
	line.data = NULL;
	line.len = 0;
	line.cap = 0;
	status = gnl_collect(&stash, &line);
	if (status >= 0 && line.data && !grow_line(&line, line.len + 1))
		status = -1;
	if (status <= 0 || stash.pos == stash.len)
		free_stash(&stash);
	if (status < 0)
	{
		free(line.data);
		return (NULL);
	}
	return (line.data);
}
