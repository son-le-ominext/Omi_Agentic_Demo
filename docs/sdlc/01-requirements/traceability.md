# Traceability Matrix (RTM)

Single source of truth for ID links. Machine-parsed — keep this column order.

UAT column holds scenario id placeholders seeded at 要件定義; scenarios themselves are authored in Phase 05.

| ID | Title | Design | Tasks | Unit | Integration/System | UAT | Status |
|---|---|---|---|---|---|---|---|
| REQ-001 | Create a task with a title | DSN-001, DSN-002, DSN-008, DSN-009, DSN-010, DSN-011 | TSK-001, TSK-002, TSK-003, TSK-004 | UT-001, UT-004, UT-008 | — | UAT-001 | active |
| REQ-002 | Reject invalid titles on create | DSN-002, DSN-006, DSN-010, DSN-011 | TSK-002, TSK-004 | UT-002, UT-003, UT-009, UT-010 | — | UAT-002 | active |
| REQ-003 | List all tasks in creation order | DSN-001, DSN-003, DSN-008, DSN-009, DSN-011 | TSK-001, TSK-003, TSK-004 | UT-004, UT-011 | — | UAT-003 | active |
| REQ-004 | Complete a task | DSN-004, DSN-009, DSN-010, DSN-011 | TSK-003, TSK-004 | UT-005, UT-012 | — | UAT-004 | active |
| REQ-005 | Delete a task permanently | DSN-005, DSN-009, DSN-010, DSN-011 | TSK-003, TSK-004 | UT-007, UT-014 | — | UAT-005 | active |
| REQ-006 | Unknown task id returns not found | DSN-004, DSN-005, DSN-006, DSN-011, DSN-013 | TSK-003, TSK-004 | UT-006, UT-007, UT-013, UT-015, UT-016, UT-020 | — | UAT-006 | active |
| REQ-007 | Tasks persist across process restart | DSN-007, DSN-008, DSN-011 | TSK-001 | UT-017, UT-018, UT-019 | — | UAT-007 | active |
| NFR-001 | Local single-user response time | DSN-012 | TSK-001 | — | — | — | active |
| NFR-002 | SQLite durability for restart | DSN-007, DSN-008 | TSK-001 | — | — | — | active |
| NFR-003 | Error clarity without auth surface | DSN-006, DSN-013 | TSK-003, TSK-004 | — | — | — | active |
