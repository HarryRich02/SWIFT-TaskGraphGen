/* Minimal stand-in for SWIFT's scheduler.h: same call signatures, but it only
 * records tasks and unlocks so the built graph can be dumped and checked. */
#ifndef STUB_SCHEDULER_H
#define STUB_SCHEDULER_H

#include <stddef.h>

#include "task_types.h"

#define STUB_MAX_TASKS 256
#define STUB_MAX_UNLOCKS 1024

enum task_subtypes { task_subtype_none = 0 };

struct cell {
  int id;
};

struct task {
  enum task_types type;
  enum task_subtypes subtype;
  struct cell *ci, *cj;
};

struct scheduler {
  struct task tasks[STUB_MAX_TASKS];
  int nr_tasks;
  struct task *unlock_from[STUB_MAX_UNLOCKS];
  struct task *unlock_to[STUB_MAX_UNLOCKS];
  int nr_unlocks;
};

struct task *scheduler_addtask(struct scheduler *s, enum task_types type,
                               enum task_subtypes subtype, long long flags,
                               int implicit, struct cell *ci, struct cell *cj);

void scheduler_addunlock(struct scheduler *s, struct task *ta,
                         struct task *tb);

#endif /* STUB_SCHEDULER_H */
