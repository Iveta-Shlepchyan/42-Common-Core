/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   checker_bonus.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ishlepch <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/27 19:21:21 by ishlepch          #+#    #+#             */
/*   Updated: 2026/12/02 12:19:02 by ishlepch         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "checker_bonus.h"

static int	do_op(char *op, t_stack **a, t_stack **b,
		t_config *config)
{
	if (!ft_strncmp(op, "sa", 3))
		return (sa(a, config), 1);
	else if (!ft_strncmp(op, "sb", 3))
		return (sb(b, config), 1);
	else if (!ft_strncmp(op, "ss", 3))
		return (ss(a, b, config), 1);
	else if (!ft_strncmp(op, "pa", 3))
		return (pa(a, b, config), 1);
	else if (!ft_strncmp(op, "pb", 3))
		return (pb(a, b, config), 1);
	else if (!ft_strncmp(op, "ra", 3))
		return (ra(a, config), 1);
	else if (!ft_strncmp(op, "rb", 3))
		return (rb(b, config), 1);
	else if (!ft_strncmp(op, "rr", 3))
		return (rr(a, b, config), 1);
	else if (!ft_strncmp(op, "rra", 4))
		return (rra(a, config), 1);
	else if (!ft_strncmp(op, "rrb", 4))
		return (rrb(b, config), 1);
	else if (!ft_strncmp(op, "rrr", 4))
		return (rrr(a, b, config), 1);
	return (print_error("Invalid operation", 0));
}

int	do_operation(char *op, t_stack **a, t_stack **b,
		t_config *config)
{
	int	len;

	len = ft_strlen(op);
	if (len > 0 && op[len - 1] == '\n')
		op[len - 1] = '\0';
	return (do_op(op, a, b, config));
}

int	print_error(const char *debug_info, int debug_mode)
{
	ft_putstr_fd("Error\n", 2);
	if (debug_mode)
		ft_printf("%s\n", debug_info);
	return (0);
}

static int	parse_ops(t_stack **a, t_stack **b,
		t_config *config)
{
	char		*curr_op;

	curr_op = get_next_line(0);
	while (curr_op)
	{
		if (!do_operation(curr_op, a, b, config))
			return (free(curr_op), free_stack(*a),
				free_stack(*b), 0);
		free(curr_op);
		curr_op = get_next_line(0);
	}
	return (1);
}

int	main(int argc, char **argv)
{
	t_config	config;
	t_stack		*stack_a;
	t_stack		*stack_b;

	if (argc < 2)
		return (0);
	stack_a = NULL;
	stack_b = NULL;
	ft_bzero(&config, sizeof(config));
	config.checker = 1;
	config.size = parse_arguments(argc, argv, &stack_a, 1);
	if (!config.size)
		return (free_stack(stack_a), 1);
	if (!parse_ops(&stack_a, &stack_b, &config))
		return (1);
	if (!stack_b && is_sorted(stack_a))
		ft_putstr_fd("OK\n", 1);
	else
		ft_putstr_fd("KO\n", 1);
	free_stack(stack_a);
	free_stack(stack_b);
	return (0);
}
