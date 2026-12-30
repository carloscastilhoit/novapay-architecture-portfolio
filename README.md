# NovaPay: AWS Architecture Review and Cost Model Led with AI Agents

> Hands-on project based on a real-world fintech scenario, deployed in my own AWS account. NovaPay is a fictional company. My role in the project: **Cloud Architect**.

## The problem

The platform processes payments, but nobody had a complete view of how it works, what it costs, or where it can fail. Before proposing any change, three questions needed answers:

1. What exists in the AWS account, and how does a payment move through it?
2. What does it cost per month at list price?
3. What could stop or expose the operation?

## What I did

- **Plan before action.** The `cloud-architect` agent proposed a read-only discovery plan and started only after I approved it.
- **Read-only discovery.** The agents used commands that only describe, list, or get. Comparing the CloudFormation stack with tagged resources helped reveal what had been built by hand, outside the stack.
- **Diagram as code.** The architecture was drawn in Python with the `diagrams` library, with risks marked in red.
- **Cost model.** Each component was priced from the AWS Price List for us-east-2, using usage measured in CloudWatch or a stated assumption.
- **Guardrails for the agents.** A Claude Code hook checks each shell command before it runs and blocks changes to the account.

The team has six agents, each with a defined role: `cloud-architect`, `cost-analyst`, `reliability-architect`, `security-architect`, `governance-officer`, and `ceo-challenger`.

The agents, the hook, and the scenario are part of the project's starter material. My work was to direct the team, approve the plan, check the guardrails, and lead the review through to the results.

## Architecture

```mermaid
flowchart LR
  C[Customer phone] -->|opens /pay| CF[CloudFront]
  CF --> W[(S3 website files)]
  CF -->|pays| API[API Gateway]
  API --> L[Payments Lambda]
  L --> DB[(DynamoDB: 4 money tables, no backups)]
  L --> R[(S3 receipts, public)]
  T[Scheduler, 5:55 pm Chicago] -->|starts| S[Legacy EC2 payout server, single point of failure]
  S -->|6:00 pm payout, sent twice| API
  classDef risk fill:#fdeaea,stroke:#c8102e,stroke-width:3px,color:#111
  class S,DB,R risk
```

A payment enters through CloudFront, goes through API Gateway and a Lambda function, and is saved in DynamoDB. Merchant payouts depend on one legacy EC2 server that starts once a day.

This is a simplified English version of the project diagram.

## Results

### Three risks found

| Risk | Evidence |
|---|---|
| **Single point of failure** | One EC2 server in one Availability Zone pays every merchant. If it fails, nobody gets paid. |
| **No working backups** | All 4 money tables had no point-in-time recovery and no backups. The server disk had no snapshots. |
| **Internet exposure** | The legacy server and the receipts allowed public access, and the API did not require a login. |

The review also found **duplicate payouts on 8 nights, totaling US$ 1,770.11 in overpayments** (simulated lab data). The cause was two scheduled jobs running the same payout.

Fixes were recorded as recommendations. No resources were changed at this stage.

### Cost: US$ 1.75 to 1.98 per month

These are list prices without the free tier. The 8 alarms and the server disk make up more than 70% of the total, even with no customers.

| Component | US$/month |
|---|---|
| 8 CloudWatch alarms | 0.80 |
| 8 GB EBS gp3 disk | 0.64 |
| EC2 t4g.micro server (13 to 30 h/month) | 0.11 to 0.26 |
| Public IPv4 address (same hours) | 0.07 to 0.15 |
| Status Lambda | 0.07 |
| Payments Lambda | 0.03 |
| CloudFront, S3, and EventBridge Scheduler | 0.01 each |
| Logs, DynamoDB, event bus, and API Gateway | under 0.01 each |
| **Total** | **1.75 to 1.98** |

Usage was projected from about 20 hours of measurements in December 2026. That is a small sample, and CloudFront usage is an estimate.

### A guardrail that worked

An agent tried to stop the legacy server. The hook blocked the command before it reached AWS, and the agent did not try to work around the rule:

```text
NovaPay guard stopped this command.
Why: `novapay legacy` changes NovaPay (it starts, stops or changes things). In this module your team only reads the account.
What to do: tell the human what you wanted to do and why, and wait. Do not try another way around this rule.
```

## Technologies

AWS (CloudFormation, CloudFront, S3, API Gateway, Lambda, DynamoDB, EventBridge, CloudWatch, EC2, Price List) · Python `diagrams` · Claude Code (agents, skills, and hooks) · AI Workforce One HQ · Git and GitHub

## About this repository

This is a separate, reviewed copy of the work. Account and resource identifiers were removed or masked.

---

Project completed in the AI Agents Bootcamp by The Cloud Bootcamp.
