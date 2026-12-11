# Runbook: Disk full on a node

## Symptoms
Writes fail with "No space left on device". On Kubernetes nodes you may see the DiskPressure condition and pods being evicted.

## Diagnose
Run `df -h` to find the full filesystem and `du -xh / --max-depth=2 | sort -h | tail` to find what is using space. Common culprits are container images, old log files and core dumps. On Kubernetes, check `kubectl describe node <name>` for DiskPressure.

## Fix
Remove unused images with `crictl rmi --prune` or `docker system prune`. Set up log rotation so logs cannot grow forever. If a database volume is full, expand the persistent volume instead of deleting data. Alert when disk usage passes 80 percent.
