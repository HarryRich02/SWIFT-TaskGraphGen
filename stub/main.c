/* Build the generated graph for one cell and print it as DOT, with edges
 * sorted so it can be diffed against the DOT generate.py derives from YAML. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "scheduler.h"
#include "task_types.h"

static int cmp_str(const void *a, const void *b) {
  return strcmp(*(char *const *)a, *(char *const *)b);
}

int main(void) {
  static struct scheduler s;
  struct cell c = {0};

  GEN_MAKETASKS(&s, &c);

  char **lines = malloc(s.nr_unlocks * sizeof(char *));
  for (int i = 0; i < s.nr_unlocks; i++) {
    lines[i] = malloc(256);
    snprintf(lines[i], 256, "  %s -> %s;",
             taskID_names[s.unlock_from[i]->type],
             taskID_names[s.unlock_to[i]->type]);
  }
  qsort(lines, s.nr_unlocks, sizeof(char *), cmp_str);

  printf("digraph %s {\n", GEN_GRAPH_NAME);
  for (int i = 0; i < s.nr_unlocks; i++) {
    printf("%s\n", lines[i]);
    free(lines[i]);
  }
  printf("}\n");
  free(lines);
  return 0;
}
