# Runbook: Roll back a bad deployment

## When to roll back
Roll back first and investigate later if error rates rise or a key user flow breaks within 30 minutes of a deploy. Do not try to fix forward during an incident unless the fix is one line and already reviewed.

## Kubernetes rollback
Run `kubectl rollout history deployment/<name>` to see revisions, then `kubectl rollout undo deployment/<name>` to go back one revision, or add `--to-revision=<n>` for a specific one. Watch progress with `kubectl rollout status deployment/<name>`.

## Database migrations
A rollback does not undo database migrations. If the release ran a migration that dropped or renamed a column, the old version may crash. This is why migrations should be backward compatible: add the new column first, deploy, and remove the old column in a later release.

## After the rollback
Post in the incident channel, pause the deploy pipeline, and open a ticket for the root cause.
