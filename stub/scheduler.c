#include "scheduler.h"

#include <stdio.h>
#include <stdlib.h>

struct task *scheduler_addtask(struct scheduler *s, enum task_types type,
                               enum task_subtypes subtype, long long flags,
                               int implicit, struct cell *ci, struct cell *cj) {
  (void)flags;
  (void)implicit;
  if (s->nr_tasks >= STUB_MAX_TASKS) {
    fprintf(stderr, "stub: too many tasks\n");
    exit(1);
  }
  struct task *t = &s->tasks[s->nr_tasks++];
  t->type = type;
  t->subtype = subtype;
  t->ci = ci;
  t->cj = cj;
  return t;
}

void scheduler_addunlock(struct scheduler *s, struct task *ta,
                         struct task *tb) {
  if (s->nr_unlocks >= STUB_MAX_UNLOCKS) {
    fprintf(stderr, "stub: too many unlocks\n");
    exit(1);
  }
  s->unlock_from[s->nr_unlocks] = ta;
  s->unlock_to[s->nr_unlocks] = tb;
  s->nr_unlocks++;
}
