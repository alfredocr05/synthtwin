# synthtwin — where the project stands

*Version 0.1.1, 2026-12-31. The work continues in
Phase 4, reopened on 2026-09-12; Phase 5 waits on it.*

This page told the project's story phase by phase until 2026-09-14 and
then went stale: it still said that an analysis of two columns at once
meant nothing on a twin, which stopped being true when the relations
between columns were built. It now says where to read what is current,
so it cannot fall behind again.

## In two sentences

synthtwin makes a synthetic twin of one table of health data on the
computer that holds the table, with no network, so that analysis code
can be written and tested on the twin and then run unchanged on the real
table inside the protected area, where that run gives the results. Each
column of the twin behaves like the same column of the table and, where
the twin is drawn from the inside record kept on that computer, the
columns relate to each other approximately as the table's do: any effect
the twin shows is checked on the real table, and nothing guarantees that
code which runs on the twin runs on the table.

## Where to read the rest

- **What synthtwin is and how to start, in one plain page:** `README.md`.
- **What it does, how to install it and what it does not do yet, for IT
  staff, statisticians and reviewers:** `docs/TECHNICAL.md`.
- **How to make a twin, step by step, and every known limit of version
  0.1.1 with the work planned for it:** `docs/MANUAL.md`, sections 9
  and 10.
- **The first run on a real table:** `docs/FIRST-RUN-CHECKLIST.md`.
- **What version 0.1.1 holds and how it was measured:** the release
  notes at the top of `CHANGELOG.md`.
- **Where the work stands, what the owner has decided and what is
  broken now:** `docs/STATE.md`.
- **The security model, and how a release is made and checked:**
  `SECURITY.md`.

**Also true:** synthtwin is not a formal privacy mechanism and claims no
differential-privacy property; numbers computed on a twin are not
scientific results; and all six files a run leaves carry facts computed
from the real table, so the institution's rules for real-derived
material apply to all six.
