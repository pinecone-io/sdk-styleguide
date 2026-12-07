<!-- expect: SDKIssue.TranscriptVoice SDKIssue.RelativeTime SDKIssue.UnglossedReference SDKIssue.UnbackedClaim SDKIssue.NotApplicable SDKProse.LocalPath -->
# `list_indexes` returns an empty list for a project with two indexes

The testing sub-agent found this on its first pass.

I saw it yesterday against the staging project.

This waits on #476.

I fully verified the fix.

The log is in `/home/sam/logs/run.txt`.

## Workaround

N/A
