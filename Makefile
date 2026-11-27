# Run inside WSL after `python generate.py hydro.yml` (needs build-essential, clang-format).
CC ?= gcc
CFLAGS ?= -std=gnu99 -Wall -Wextra -Werror -Iout -Istub
OUT := out
GEN := $(OUT)/maketasks.c $(OUT)/task_types.h

.PHONY: all check format-check clean

all: check format-check

$(OUT)/graph: $(GEN) stub/main.c stub/scheduler.c stub/scheduler.h
	$(CC) $(CFLAGS) -o $@ $(OUT)/maketasks.c stub/scheduler.c stub/main.c

$(OUT)/actual.dot: $(OUT)/graph
	./$(OUT)/graph > $@

# End-to-end: the DAG the C code builds must equal the DAG the YAML declares.
check: $(OUT)/actual.dot
	diff -u $(OUT)/expected.dot $(OUT)/actual.dot && echo "OK: generated C builds the declared graph"

# generate.py formats its output; this verifies with the WSL clang-format.
format-check:
	clang-format --dry-run -Werror $(GEN) && echo "OK: generated C is clang-format clean"

clean:
	rm -f $(OUT)/graph $(OUT)/actual.dot
