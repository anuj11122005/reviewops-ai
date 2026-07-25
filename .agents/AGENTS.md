# Agent Development Rules

## Persistence and Safety
- **Commit Before Testing**: Uncommitted working-tree changes can be silently destroyed by any later `git checkout`, `git restore`, or `git reset` commands (even ones targeting unrelated files, e.g. when cleaning up hacks). Whenever a major architecture or logic change is written, **commit it immediately** before running live tests, debugging, or cleanup commands. Not at the end of the session—commit first, verify second.
