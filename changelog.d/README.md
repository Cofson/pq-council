# Changelog fragments

Each pull request adds its changelog entry here as its own file instead of editing
`CHANGELOG.md`, so open pull requests never conflict with each other on the
"Unreleased" section.

- One file per pull request, named after the branch: `changelog.d/<branch-name>.md`.
- The file holds the finished entry: one or more Markdown list items (`- ...`), written
  exactly as they should appear in `CHANGELOG.md`.
- The release pull request moves every fragment into `CHANGELOG.md` under the new version
  heading and deletes the fragment files.

A change that moves a score still explains each changed line in its fragment, as
`CONTRIBUTING.md` requires.
