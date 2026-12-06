/*
** gnl_edge_tester.c - edge cases that most public testers skip.
**
** Every test runs in its own forked child, so a crash, a hang or a sanitizer
** error only fails that one test, and static state never leaks between tests.
**
** Build (mandatory):
**   cc -g -fsanitize=address,undefined -D BUFFER_SIZE=42 \
**      get_next_line.c get_next_line_utils.c gnl_edge_tester.c -o gnl_edge
** Build (bonus): add -D BONUS and use the *_bonus.c files.
** If your FD_MAX is not 1024, pass the same -D FD_MAX=... here.
**
** Results: OK, WARN (optional behaviour or speed, not required by the
** subject) or FAIL. Leaks are reported by LeakSanitizer at child exit.
*/
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#ifdef __linux__
# include <malloc.h>
#endif

char	*get_next_line(int fd);

#ifndef BUFFER_SIZE
# define BUFFER_SIZE 42
#endif
#ifndef FD_MAX
# define FD_MAX 1024
#endif

#define OK 0
#define KO 1
#define WARN 2

#define MUST(c) do { if (!(c)) { printf("      line %d: %s\n", __LINE__, #c); \
	return (KO); } } while (0)
#define NICE(c) do { if (!(c)) { printf("      line %d: %s\n", __LINE__, #c); \
	return (WARN); } } while (0)

#ifdef BONUS
# define GATE MUST
#else
# define GATE NICE
#endif

/* ------------------------------ helpers ------------------------------ */

static double	now(void)
{
	struct timespec	t;

	clock_gettime(CLOCK_MONOTONIC, &t);
	return (t.tv_sec + t.tv_nsec / 1e9);
}

static void	show(const char *s)
{
	size_t	i;

	if (!s)
	{
		printf("NULL");
		return ;
	}
	putchar('"');
	for (i = 0; s[i] && i < 40; i++)
	{
		if (s[i] == '\n')
			printf("\\n");
		else if (s[i] == '\r')
			printf("\\r");
		else
			putchar(s[i]);
	}
	if (s[i])
		printf("...");
	putchar('"');
}

static int	make_file(const void *data, size_t len)
{
	char	path[] = "/tmp/gnl_edge_XXXXXX";
	int		fd;

	fd = mkstemp(path);
	if (fd < 0 || (len && write(fd, data, len) != (ssize_t)len))
	{
		perror("make_file");
		exit(99);
	}
	close(fd);
	fd = open(path, O_RDONLY);
	unlink(path);
	return (fd);
}

static int	make_str(const char *s)
{
	return (make_file(s, strlen(s)));
}

/* next line must equal exp (NULL means: expect NULL) */
static int	is(int fd, const char *exp)
{
	char	*l;
	int		ok;

	l = get_next_line(fd);
	ok = (!exp && !l) || (exp && l && strcmp(l, exp) == 0);
	if (!ok)
	{
		printf("      fd %d: expected ", fd);
		show(exp);
		printf(", got ");
		show(l);
		printf("\n");
	}
	free(l);
	return (ok);
}

/* long line compare without printing it */
static int	is_big(int fd, const char *exp, size_t n)
{
	char	*l;
	int		ok;

	l = get_next_line(fd);
	ok = (l && strlen(l) == n && memcmp(l, exp, n) == 0);
	if (!ok)
		printf("      long line mismatch (%s, wanted %zu bytes)\n",
			l ? "got a line" : "got NULL", n);
	free(l);
	return (ok);
}

/* line that contains '\0' bytes */
static int	is_n(int fd, const char *exp, size_t n)
{
	char	*l;
	int		ok;

	l = get_next_line(fd);
#ifdef __linux__
	ok = (l && malloc_usable_size(l) >= n + 1
			&& memcmp(l, exp, n) == 0 && l[n] == '\0');
#else
	ok = 1;
	(void)exp;
	(void)n;
#endif
	if (!ok)
		printf("      line with NUL bytes not preserved\n");
	free(l);
	return (ok);
}

/* ------------------------- basic shapes of input ---------------------- */

static int	t_empty_file(void)
{
	int	fd = make_str("");

	MUST(is(fd, NULL));
	MUST(is(fd, NULL));
	return (OK);
}

static int	t_only_newlines(void)
{
	int	fd = make_str("\n\n\n");

	MUST(is(fd, "\n"));
	MUST(is(fd, "\n"));
	MUST(is(fd, "\n"));
	MUST(is(fd, NULL));
	return (OK);
}

static int	t_single_chars(void)
{
	int	a = make_str("a");
	int	b = make_str("\n");

	MUST(is(a, "a"));
	MUST(is(a, NULL));
	MUST(is(b, "\n"));
	MUST(is(b, NULL));
	return (OK);
}

static int	t_mixed_blank_lines(void)
{
	int	fd = make_str("a\n\nb\n\n\nc");

	MUST(is(fd, "a\n"));
	MUST(is(fd, "\n"));
	MUST(is(fd, "b\n"));
	MUST(is(fd, "\n"));
	MUST(is(fd, "\n"));
	MUST(is(fd, "c"));
	MUST(is(fd, NULL));
	return (OK);
}

static int	t_crlf_and_tabs(void)
{
	int	fd = make_str("a\r\n\tb\r\nc\r");

	MUST(is(fd, "a\r\n"));
	MUST(is(fd, "\tb\r\n"));
	MUST(is(fd, "c\r"));
	MUST(is(fd, NULL));
	return (OK);
}

static int	t_repeated_eof(void)
{
	int	fd = make_str("a\n");

	MUST(is(fd, "a\n"));
	MUST(is(fd, NULL));
	MUST(is(fd, NULL));
	MUST(is(fd, NULL));
	return (OK);
}

/* line lengths right around multiples of BUFFER_SIZE, with/without '\n' */
static int	t_boundaries(void)
{
	long	k, d, len;
	int		nl, fd;
	char	*exp, *content;

	for (k = 1; k <= 3; k++)
		for (d = -1; d <= 1; d++)
			for (nl = 0; nl <= 1; nl++)
			{
				len = k * BUFFER_SIZE + d;
				if (len < 0 || len > 2000000)
					continue ;
				exp = calloc(len + 2, 1);
				content = calloc(len + 16, 1);
				memset(exp, 'x', len);
				memset(content, 'x', len);
				if (nl)
				{
					exp[len] = '\n';
					strcat(content, "\nend\n");
				}
				fd = make_str(content);
				if (len + nl == 0)
					MUST(is(fd, NULL));
				else if (!is_big(fd, exp, len + nl)
					|| (nl && !is(fd, "end\n")) || !is(fd, NULL))
				{
					printf("      failed for len=%ld newline=%d\n", len, nl);
					return (KO);
				}
				free(exp);
				free(content);
				close(fd);
			}
	return (OK);
}

/* ----------------------------- speed / size --------------------------- */

static int	t_long_line(void)
{
	size_t	n = 500000;
	char	*buf = malloc(n + 6);
	double	t0;
	int		fd;

	memset(buf, 'x', n);
	memcpy(buf + n, "\ntail", 5);
	t0 = now();
	fd = make_file(buf, n + 5);
	MUST(is_big(fd, buf, n + 1));
	MUST(is(fd, "tail"));
	MUST(is(fd, NULL));
	fd = make_file(buf, n);
	MUST(is_big(fd, buf, n));
	MUST(is(fd, NULL));
	t0 = now() - t0;
	free(buf);
	printf("      took %.2fs\n", t0);
	NICE(t0 < 5.0);
	return (OK);
}

/* many short lines: exposes quadratic "shift leftover after every line" */
static int	t_many_short_lines(void)
{
	size_t	lines = 50000, i;
	char	*buf = malloc(lines * 3 + 1);
	double	t0;
	int		fd;

	for (i = 0; i < lines; i++)
		memcpy(buf + i * 3, "ab\n", 3);
	fd = make_file(buf, lines * 3);
	t0 = now();
	for (i = 0; i < lines; i++)
		MUST(is(fd, "ab\n"));
	MUST(is(fd, NULL));
	t0 = now() - t0;
	free(buf);
	printf("      took %.2fs\n", t0);
	NICE(t0 < 5.0);
	return (OK);
}

/* --------------------------- invalid file descriptors ----------------- */

static int	t_invalid_fds(void)
{
	int	closed = make_str("x\n");
	int	dirfd = open(".", O_RDONLY);
	int	wronly = open("/dev/null", O_WRONLY);
	int	never = 500;
	int	round;

	close(closed);
	if (fcntl(never, F_GETFD) != -1)
		never = -1;
	for (round = 0; round < 2; round++)
	{
		MUST(is(-1, NULL));
		MUST(is(INT_MIN, NULL));
		MUST(is(INT_MAX, NULL));
		MUST(is(FD_MAX, NULL));
		MUST(is(FD_MAX + 1, NULL));
		MUST(is(closed, NULL));
		MUST(is(dirfd, NULL));
		MUST(is(wronly, NULL));
		MUST(is(never, NULL));
	}
	return (OK);
}

/* a bad call must not destroy the buffered data of a good fd */
static int	t_bad_call_keeps_good_fd(void)
{
	int	good = make_str("one\ntwo\nthree\n");
	int	closed = make_str("x\n");

	close(closed);
	MUST(is(good, "one\n"));
	is(-1, NULL);
	GATE(is(good, "two\n"));
	is(closed, NULL);
	GATE(is(good, "three\n"));
	GATE(is(good, NULL));
	return (OK);
}

/* ----------------------- short reads, stdin, odd files ---------------- */

static int	t_pipe_short_reads(void)
{
	int			p[2];
	pid_t		pid;
	const char	*parts[] = {"he", "llo\nwor", "ld\n\nlast", NULL};
	int			i;

	if (pipe(p) < 0)
		return (KO);
	pid = fork();
	if (pid == 0)
	{
		close(p[0]);
		for (i = 0; parts[i]; i++)
		{
			write(p[1], parts[i], strlen(parts[i]));
			usleep(20000);
		}
		close(p[1]);
		_exit(0);
	}
	close(p[1]);
	MUST(is(p[0], "hello\n"));
	MUST(is(p[0], "world\n"));
	MUST(is(p[0], "\n"));
	MUST(is(p[0], "last"));
	MUST(is(p[0], NULL));
	waitpid(pid, NULL, 0);
	return (OK);
}

static int	t_stdin_fd0(void)
{
	int	fd = make_str("in\nput");
	int	saved = dup(0);

	dup2(fd, 0);
	close(fd);
	MUST(is(0, "in\n"));
	MUST(is(0, "put"));
	MUST(is(0, NULL));
	dup2(saved, 0);
	return (OK);
}

static int	t_append_after_eof(void)
{
	char	path[] = "/tmp/gnl_edge_app_XXXXXX";
	int		w = mkstemp(path);
	int		r = open(path, O_RDONLY);

	unlink(path);
	write(w, "a\n", 2);
	MUST(is(r, "a\n"));
	MUST(is(r, NULL));
	write(w, "b\n", 2);
	NICE(is(r, "b\n"));
	NICE(is(r, NULL));
	return (OK);
}

static int	t_nul_bytes(void)
{
#ifdef __linux__
	int	fd = make_file("ab\0cd\nef\0\n", 10);

	NICE(is_n(fd, "ab\0cd\n", 6));
	NICE(is_n(fd, "ef\0\n", 4));
	NICE(is(fd, NULL));
#endif
	return (OK);
}

/* close a half-read fd, reopen another file that gets the same fd number */
static int	t_reused_fd_number(void)
{
	int	a = make_str("aaa\nbbb\n");
	int	b;

	MUST(is(a, "aaa\n"));
	close(a);
	b = make_str("xxx\n");
	if (a != b)
	{
		printf("      (skipped: fd number was not reused)\n");
		return (OK);
	}
	NICE(is(b, "xxx\n"));
	return (OK);
}

/* ------------------------------- bonus only --------------------------- */

#ifdef BONUS
static int	t_interleave(void)
{
	int	a = make_str("a1\na2\na3\n");
	int	b = make_str("b1\n\nb3");
	int	c = make_str("c1\nc2\n");

	MUST(is(a, "a1\n"));
	MUST(is(b, "b1\n"));
	MUST(is(c, "c1\n"));
	MUST(is(a, "a2\n"));
	MUST(is(b, "\n"));
	MUST(is(c, "c2\n"));
	MUST(is(a, "a3\n"));
	MUST(is(b, "b3"));
	MUST(is(c, NULL));
	MUST(is(a, NULL));
	MUST(is(b, NULL));
	MUST(is(c, NULL));
	return (OK);
}

/* the "invalid fd between valid fds" scenario: must not leak or corrupt */
static int	t_invalid_between_valid(void)
{
	int		a = make_str("a1\na2\na3\n");
	int		b = make_str("b1\nb2\nb3\n");
	int		closed = make_str("x\n");
	char	ea[8], eb[8];
	int		i;

	close(closed);
	for (i = 1; i <= 3; i++)
	{
		snprintf(ea, sizeof ea, "a%d\n", i);
		snprintf(eb, sizeof eb, "b%d\n", i);
		MUST(is(a, ea));
		MUST(is(-1, NULL));
		MUST(is(b, eb));
		MUST(is(FD_MAX, NULL));
		MUST(is(closed, NULL));
		MUST(is(INT_MAX, NULL));
	}
	MUST(is(a, NULL));
	MUST(is(b, NULL));
	return (OK);
}

/* a failing fd (directory) in the middle must not touch the others */
static int	t_error_fd_isolated(void)
{
	int	a = make_str("a1\na2\n");
	int	d = open(".", O_RDONLY);

	MUST(is(a, "a1\n"));
	MUST(is(d, NULL));
	MUST(is(a, "a2\n"));
	MUST(is(a, NULL));
	return (OK);
}

static int	t_many_fds(void)
{
	int		fds[100];
	char	s[64], e[64];
	int		i;

	for (i = 0; i < 100; i++)
	{
		snprintf(s, sizeof s, "file%d\nsecond%d\n", i, i);
		fds[i] = make_str(s);
	}
	for (i = 0; i < 100; i++)
	{
		snprintf(e, sizeof e, "file%d\n", i);
		MUST(is(fds[i], e));
	}
	for (i = 99; i >= 0; i--)
	{
		snprintf(e, sizeof e, "second%d\n", i);
		MUST(is(fds[i], e));
	}
	for (i = 0; i < 100; i++)
		MUST(is(fds[i], NULL));
	return (OK);
}

static int	t_highest_valid_fd(void)
{
	int	f = make_str("top\nfd\n");
	int	low = make_str("low\n");

	if (dup2(f, FD_MAX - 1) < 0)
	{
		printf("      (skipped: cannot dup2 to %d, check ulimit -n)\n",
			FD_MAX - 1);
		return (OK);
	}
	MUST(is(FD_MAX - 1, "top\n"));
	MUST(is(low, "low\n"));
	MUST(is(FD_MAX - 1, "fd\n"));
	MUST(is(FD_MAX - 1, NULL));
	return (OK);
}

static int	t_pipe_and_file_interleaved(void)
{
	int	p[2];
	int	f = make_str("f1\nf2\n");

	if (pipe(p) < 0)
		return (KO);
	write(p[1], "p1\np2", 5);
	close(p[1]);
	MUST(is(p[0], "p1\n"));
	MUST(is(f, "f1\n"));
	MUST(is(p[0], "p2"));
	MUST(is(f, "f2\n"));
	MUST(is(p[0], NULL));
	MUST(is(f, NULL));
	return (OK);
}
#endif

/* -------------------------------- runner ------------------------------ */

typedef struct s_test
{
	const char	*name;
	int			(*fn)(void);
}	t_test;

static const t_test	g_tests[] = {
	{"empty file", t_empty_file},
	{"only newlines", t_only_newlines},
	{"single characters", t_single_chars},
	{"blank lines mixed with text", t_mixed_blank_lines},
	{"CRLF and tabs", t_crlf_and_tabs},
	{"repeated calls after EOF", t_repeated_eof},
	{"line lengths around BUFFER_SIZE", t_boundaries},
	{"one very long line (500 KB)", t_long_line},
	{"50000 short lines (speed)", t_many_short_lines},
	{"invalid fds (-1, INT_MIN/MAX, FD_MAX, closed, dir, write-only)",
		t_invalid_fds},
	{"bad call must not destroy a good fd's buffered data",
		t_bad_call_keeps_good_fd},
	{"pipe with short reads (child writes in pieces)", t_pipe_short_reads},
	{"fd 0 (stdin)", t_stdin_fd0},
	{"[optional] new data appended after EOF", t_append_after_eof},
	{"[optional] NUL bytes inside the data", t_nul_bytes},
	{"[optional] fd number reused after close mid-file", t_reused_fd_number},
#ifdef BONUS
	{"bonus: interleaved fds, one ends early", t_interleave},
	{"bonus: invalid fds between valid fds (leak/corruption)",
		t_invalid_between_valid},
	{"bonus: failing fd does not affect others", t_error_fd_isolated},
	{"bonus: 100 fds at once", t_many_fds},
	{"bonus: highest valid fd (FD_MAX - 1)", t_highest_valid_fd},
	{"bonus: pipe and file interleaved", t_pipe_and_file_interleaved},
#endif
	{NULL, NULL}
};

int	main(void)
{
	int		i, status, ok = 0, warn = 0, fail = 0;
	pid_t	pid;
	int		tty = isatty(1);

	printf("BUFFER_SIZE=%d  FD_MAX=%d  mode=%s\n\n", BUFFER_SIZE, FD_MAX,
#ifdef BONUS
		"bonus"
#else
		"mandatory"
#endif
	);
	for (i = 0; g_tests[i].fn; i++)
	{
		fflush(stdout);
		pid = fork();
		if (pid == 0)
		{
			alarm(30);
			status = g_tests[i].fn();
			fflush(stdout);
			exit(status);
		}
		waitpid(pid, &status, 0);
		if (WIFSIGNALED(status))
		{
			printf("%s[FAIL]%s %s -> %s\n", tty ? "\033[31m" : "",
				tty ? "\033[0m" : "", g_tests[i].name,
				WTERMSIG(status) == SIGALRM ? "TIMEOUT (hang/infinite loop)"
				: "CRASH (signal)");
			fail++;
		}
		else if (WEXITSTATUS(status) == OK)
		{
			printf("%s[ OK ]%s %s\n", tty ? "\033[32m" : "",
				tty ? "\033[0m" : "", g_tests[i].name);
			ok++;
		}
		else if (WEXITSTATUS(status) == WARN)
		{
			printf("%s[WARN]%s %s\n", tty ? "\033[33m" : "",
				tty ? "\033[0m" : "", g_tests[i].name);
			warn++;
		}
		else
		{
			printf("%s[FAIL]%s %s (exit %d: wrong result, sanitizer error "
				"or leak)\n", tty ? "\033[31m" : "", tty ? "\033[0m" : "",
				g_tests[i].name, WEXITSTATUS(status));
			fail++;
		}
	}
	printf("\n%d ok, %d warn, %d fail\n", ok, warn, fail);
	return (fail != 0);
}
