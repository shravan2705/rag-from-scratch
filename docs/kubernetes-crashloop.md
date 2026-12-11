# Runbook: Pod in CrashLoopBackOff

## Symptoms
A pod restarts again and again. `kubectl get pods` shows status CrashLoopBackOff and the RESTARTS count keeps going up. Kubernetes waits longer between each restart, up to five minutes.

## Diagnose
Run `kubectl describe pod <name>` and read the Events section at the bottom. Then run `kubectl logs <name> --previous` to see the logs of the container that crashed, not the new one that is starting.
Exit code 137 means the container was killed, usually because it ran out of memory (OOMKilled). Exit code 1 usually means the application itself failed, for example a missing environment variable or a config file it could not read.

## Fix
For OOMKilled, raise `resources.limits.memory` or fix the memory leak. For a missing config, check the ConfigMap and Secret names in the deployment. If a liveness probe kills a slow-starting app, add a startupProbe or raise `initialDelaySeconds`.
