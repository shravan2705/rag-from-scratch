# Runbook: TLS certificate expired or expiring

## Symptoms
Browsers show "Your connection is not private" and API clients fail with "certificate has expired" or "x509: certificate signed by unknown authority".

## Diagnose
Check the expiry date with `openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -noout -dates`. In Kubernetes with cert-manager, run `kubectl get certificates -A` and `kubectl describe certificate <name>` to see why renewal failed. A common cause is the ACME HTTP-01 challenge being blocked by an ingress rule or firewall.

## Fix
Fix the challenge path and let cert-manager retry, or delete the failed CertificateRequest to force a new attempt. Alert on certificates that expire in less than 14 days so this never becomes an outage.
