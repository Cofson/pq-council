# Releasing

1. Merge every pull request for the release with **Squash and merge**, so each commit on `main` is signed by GitHub.
2. Run the `batch` workflow on `main` (Actions → batch → Run workflow) and check its summary: no `Score changed` or `Pin` warnings, and the dashboard shows no "out of date" card.
3. Set the version in `pyproject.toml` and `pqcouncil/__init__.py`, date the top section of `CHANGELOG.md`, and update the status line in the README. Merge that as the release PR.
4. Tag the squashed release commit on `main` and push the tag:

   ```bash
   git checkout main && git pull
   git tag -s v1.0.0 -m "PQ Council 1.0.0"   # or -a if you do not sign tags
   git push origin v1.0.0
   ```

5. Create the GitHub release from the tag (Releases → Draft a new release), paste the changelog section as the notes, and attach nothing: the dashboard and reports are the release.
6. Announce with a link to the dashboard and the explainer.

Score changes after a release go into the next version's changelog, with the lock updated in the same PR.
