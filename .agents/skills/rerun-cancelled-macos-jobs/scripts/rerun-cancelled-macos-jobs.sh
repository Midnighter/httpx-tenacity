#!/usr/bin/env bash
# Makes one pass over the open Dependabot pull requests and reruns each finished
# workflow run on the PR's head commit whose only unsuccessful jobs are cancelled
# macOS jobs. It skips PRs and runs from forks. Prints one line per skipped PR
# and per run that is pending, rerun, or has other unsuccessful jobs, and ends
# with "pending: N", the number of runs that are still queued or running,
# including the ones it reran.
#
# Usage: rerun-cancelled-macos-jobs.sh [--dry-run] [OWNER/REPO]
set -euo pipefail

# Identify Dependabot by numeric account ID, not by login or app slug.
readonly dependabot_id=49699333 # dependabot[bot]

dry_run=false
repo=""
pending=0

# Prints the open pull requests that Dependabot opened, as
# "NUMBER HEAD_SHA HEAD_REPO" lines.
list_dependabot_prs() {
  gh api --paginate "repos/$repo/pulls?state=open&per_page=100" --jq "
    .[] | select(.user.id == $dependabot_id)
    | \"\(.number) \(.head.sha) \(.head.repo.full_name)\""
}

# Prints the workflow runs on commit $1, as tab-separated
# "RUN_ID STATUS HEAD_REPO NAME" lines.
list_runs_for_commit() {
  gh api "repos/$repo/actions/runs?head_sha=$1&per_page=100" \
    --jq '.workflow_runs[] | [.id, .status, .head_repository.full_name, .name] | @tsv'
}

# Prints "CANCELLED_MACOS OTHER_UNSUCCESSFUL ATTEMPT" for the latest attempt of
# run $1, which is the attempt the jobs endpoint returns.
summarize_run_jobs() {
  gh api "repos/$repo/actions/runs/$1/jobs?per_page=100" --jq '
    def macos: any(.labels[]; startswith("macos"));
    def ok: .conclusion == "success" or .conclusion == "skipped" or .conclusion == "neutral";
    [
      ([.jobs[] | select(.conclusion == "cancelled" and macos)] | length),
      ([.jobs[] | select((ok or (.conclusion == "cancelled" and macos)) | not)] | length),
      (.jobs[0].run_attempt // 1)
    ] | @tsv'
}

# Reruns the failed jobs of finished run $1 when its only unsuccessful jobs are
# cancelled macOS jobs. $2 labels the output lines.
rerun_if_only_macos_cancelled() {
  local run=$1 label=$2 cancelled_macos other_unsuccessful attempt
  read -r cancelled_macos other_unsuccessful attempt < <(summarize_run_jobs "$run")
  if ((cancelled_macos == 0)); then
    return
  elif ((other_unsuccessful > 0)); then
    echo "$label: NEEDS ATTENTION, $cancelled_macos cancelled macOS and $other_unsuccessful other unsuccessful jobs (attempt $attempt)"
  elif $dry_run; then
    echo "$label: would rerun $cancelled_macos cancelled macOS jobs (attempt $attempt)"
  else
    gh run rerun "$run" --failed --repo "$repo"
    echo "$label: reran $cancelled_macos cancelled macOS jobs (attempt $attempt)"
    pending=$((pending + 1))
  fi
}

# Checks every run on the head commit $2 of pull request $1.
babysit_pr() {
  local pr=$1 sha=$2 run status run_repo name label
  while IFS=$'\t' read -r run status run_repo name; do
    # A fork's pull request can carry the same commit; skip its runs.
    if [[ "$run_repo" != "$repo" ]]; then
      continue
    fi
    label="PR #$pr, run $run ($name)"
    if [[ "$status" != "completed" ]]; then
      echo "$label: $status"
      pending=$((pending + 1))
    else
      rerun_if_only_macos_cancelled "$run" "$label"
    fi
  done < <(list_runs_for_commit "$sha")
}

main() {
  if [[ "${1:-}" == "--dry-run" ]]; then
    dry_run=true
    shift
  fi
  repo="${1:-$(gh repo view --json nameWithOwner --jq .nameWithOwner)}"

  local prs entry pr sha head_repo
  mapfile -t prs < <(list_dependabot_prs)
  for entry in "${prs[@]}"; do
    read -r pr sha head_repo <<<"$entry"
    if [[ "$head_repo" != "$repo" ]]; then
      echo "PR #$pr: NEEDS ATTENTION, head branch is in $head_repo, not $repo"
      continue
    fi
    babysit_pr "$pr" "$sha"
  done

  echo "pending: $pending"
}

main "$@"
