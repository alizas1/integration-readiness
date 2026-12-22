# TrailCheck

Last updated **2026-12-22**.

Public contract for the TrailCheck API. Purchase a plan at https://trailcheck.dev/ and get an API key, then call this API with that API key and your AI model key. A full review includes 3 calls: Review, Validation, and Fix jobs. A Review takes about 3–10 minutes, and so does a Validation. Big docs can take longer.

Host: `https://agent-server-production-a722.up.railway.app`

- [SKILL.md](./SKILL.md): how an agent calls.
- [openapi.yaml](./openapi.yaml): the contract.
- [Rendered reference](https://alizas1.github.io/integration-readiness/): that same contract in the browser. 
- [arazzo.yaml](./arazzo.yaml): step order and job id handoffs.
- [TUTORIAL.md](./TUTORIAL.md): step-by-step guide for humans running a full review and applying the fixes.
- [PARTIAL-FIX-FILE.md](./PARTIAL-FIX-FILE.md): what to do when a fix file stops partway, to get the rest.
- [SIGNING.md](./SIGNING.md): TrailCheck's public key, and how to check a report or fix file's signature.
- [REPORT-TOO-LONG.md](./REPORT-TOO-LONG.md): what to do when a report is cut off at the AI reply limit.
- [llms.txt](./llms.txt): a short guide to these docs for AI agents, also at https://trailcheck.dev/llms.txt. That copy is updated by hand, so change both together.

Process:
1. Review - reads your resources, discovers use cases and gaps.
2. Validation - spins up an agent that runs a cold build to complete the use cases, validates and discovers gaps. It returns one report with the Review's findings and its own.
   **Note:** At the moment, the cold build is a paper build only: the agent works through the use cases from your resources. It doesn't run code or send authenticated requests to your API.
3. Fix - writes the fix file from that report.

Combine is an optional call intended for more complex flows, as described in [When a report is cut off at the AI reply limit](./REPORT-TOO-LONG.md).

For agents: Read [SKILL.md](./SKILL.md) before calling. 
