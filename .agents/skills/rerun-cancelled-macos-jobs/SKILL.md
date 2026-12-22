---
name: rerun-cancelled-macos-jobs
description: Reruns cancelled macOS CI jobs on open Dependabot pull requests until every run completes with success or failure. Use when asked to babysit, unstick, or restart Dependabot PRs, or when a Dependabot PR's CI shows a cancelled macOS job.
---

# Rerun cancelled macOS jobs

GitHub's hosted macOS runners are often short of capacity. A macOS job that no runner picks up is cancelled with the annotation "The job was not acquired by Runner of type hosted even after multiple attempts", and the whole CI run then concludes `failure`, which blocks the PR. No step ran, so a rerun is the fix.

The Auto-Merge Dependabot PR workflow approves and auto-merges the PRs once CI passes. Your only job is to rerun the cancelled macOS jobs. Do not approve, merge, rebase, comment on, or close any PR.

## Workflow

1. Run `scripts/rerun-cancelled-macos-jobs.sh` from the repository. It looks at the latest attempt of every workflow run on each open Dependabot PR's head commit and reruns, with `gh run rerun --failed`, each finished run whose only unsuccessful jobs are cancelled macOS jobs that never started, that is, jobs with no steps. Pass `--dry-run` to only report what it would rerun.
2. Read its output:
   - A non-zero exit means a GitHub API call or a rerun failed, for example because of a rate limit, an expired token, or a run that reached its rerun limit; the error is in the output. Report it to the user and do not treat the pass as complete.
   - `reran ...` and `queued`/`in_progress` lines count toward the final `pending: N`.
   - A `NEEDS ATTENTION` line for a run means it also has a real failure, a cancelled non-macOS job, or a macOS job that started and was then cancelled, for example by its `timeout-minutes`. A `NEEDS ATTENTION` line for a PR means its branch is in a fork. The script leaves both alone; report them to the user with the PR or run URL, and never rerun them by hand.
   - `pending: 0` with no `reran` lines means every run has completed. Report the outcome and stop.
3. While `pending` is above 0, wait for the runs to finish and run the script again. macOS jobs can wait in the queue for about 20 minutes before GitHub cancels them, so check back after about 20 minutes: subscribe this thread to CI completions for each pending PR's head commit, or set a schedule if subscriptions are unavailable. Do not poll in a loop.

Each pass reads the current PR list and head commits, so PRs that merged drop out, and PRs that Dependabot rebased are checked on their new commit.
