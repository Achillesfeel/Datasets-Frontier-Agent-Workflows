# lessons
lessons.py is not a hook but a helper command: `lessons.py add` appends one dated line (win, loss, convention or preference) to a project's LESSONS.md without reading the file; it fires on no event and has no switch (number 3995).
It served the 250,000-token milestone hook (commit ae4af61a, 7 Dec); 11 Dec added a file lock, with its test going from failing to 4/4 (number 3909; commit 595e69f2); 28 and 31 Dec changed only where its text says wider lessons go, ending at WORKS.md in the private setup repository (numbers 4547, 4538).
Versions: first is number 3995; last, and the most current, is number 4538 (the packet does not rank a best); number 3909 brought the one working fix, the lock.
