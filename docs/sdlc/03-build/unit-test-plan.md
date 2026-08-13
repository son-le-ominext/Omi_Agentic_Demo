# Unit Test Plan — 03-build

| Test | Task | Case | Type |
|---|---|---|---|
| UT-001 | TSK-002 | title stripped and accepted | happy path |
| UT-002 | TSK-002 | whitespace-only title rejected | error |
| UT-003 | TSK-002 | title longer than 200 rejected | boundary |
| UT-004 | TSK-003 | create then list preserves creation order | happy path |
| UT-005 | TSK-003 | complete is idempotent | happy path |
| UT-006 | TSK-003 | complete missing id raises TaskNotFoundError | error |
| UT-007 | TSK-003 | delete missing id raises TaskNotFoundError | error |
| UT-008 | TSK-004 | POST /tasks returns 201 resource | happy path |
| UT-009 | TSK-004 | empty title returns 422 | error |
| UT-010 | TSK-004 | missing title returns 422 | boundary |
| UT-011 | TSK-004 | list empty then ordered | happy path |
| UT-012 | TSK-004 | complete task via API | happy path |
| UT-013 | TSK-004 | complete unknown returns 404 sanitized | error |
| UT-014 | TSK-004 | delete removes task | happy path |
| UT-015 | TSK-004 | delete unknown returns 404 | error |
| UT-016 | TSK-004 | non-integer task id returns 422 | boundary |
| UT-017 | TSK-001 | init_db creates table and index on fresh file | happy path |
| UT-018 | TSK-001 | data survives on same SQLite file | happy path |
| UT-019 | TSK-001 | TASKS_DATABASE_PATH override | boundary |
| UT-020 | TSK-004 | unhandled error body has no traceback or path | error |
