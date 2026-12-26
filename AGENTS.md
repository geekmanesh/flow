# flow project rules

## Remote repository

GitHub is the only remote repository for flow.

- Use `origin` at `git@github.com:geekmanesh/flow.git`.
- Push, pull, fetch, tag, and release only through GitHub.
- Run CI/CD, issues, pull requests, and releases with GitHub Actions and the GitHub CLI (`gh`).
- Do not add, restore, or use GitLab, Hamgit, or any other Git host as a remote.
- Do not create GitLab CI files, GitLab tokens, or GitLab release scripts.

## Platform

flow supports Linux only.

- Keep CI, packaging, tests, docs, and runtime paths Linux-only.
- Do not add Windows or macOS tests, release jobs, installers, or platform-specific runtime paths.
