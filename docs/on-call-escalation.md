# Policy: On-call and escalation

## Severity levels
SEV1 means customers cannot pay or log in, or data may be lost. SEV2 means a major feature is broken or slow for many users. SEV3 is a minor issue with a workaround.

## Response times
The primary on-call engineer must acknowledge a SEV1 page within 5 minutes and a SEV2 page within 15 minutes. If the primary does not acknowledge, the page escalates to the secondary on-call automatically after 10 minutes.

## Escalation
For SEV1, open an incident channel, name an incident commander, and post updates every 30 minutes. Escalate to the engineering manager if the incident is not mitigated within one hour. Every SEV1 and SEV2 gets a blameless postmortem within five working days.
