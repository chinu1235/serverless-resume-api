# Serverless Resume API on AWS

A read-only Python REST API using API Gateway REST API, Lambda, DynamoDB and AWS SAM (CloudFormation). API keys identify usage-plan clients; they are not strong user authentication. Publish only information you intend to make public.

## Local quick start (Windows CMD)

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
python scripts/validate_project.py
python scripts/local_server.py
```

Open http://127.0.0.1:8000/resume/personal in a browser. Ctrl+C stops the server. Local mode reads JSON directly and does not emulate API Gateway keys or throttling. No AWS account needed for local tests.

| GET endpoint | Data |
|---|---|
| /resume/personal | Name and headline |
| /resume/experience | Work experience |
| /resume/education | Education |
| /resume/skills | Skills |

Edit `src/resume.json` before deployment. The included profile is a starter; verify the name, education and skills and add actual experience if applicable. No invented employers or private contact details.

## AWS deployment

See [deployment guide](docs/DEPLOYMENT.md) for complete commands, API key retrieval, seeding, verification and cleanup. AWS CLI and SAM CLI are required. The SAM template creates the DynamoDB table through CloudFormation. The seed script populates it from JSON. Lambda reads the bundled JSON to validate section names and retrieves deployed values from DynamoDB using partition key `pk=RESUME#PRIMARY` and sort key `sk=<section>`. No cloud fallback hides missing database records.

## Design

See [architecture](docs/ARCHITECTURE.md) and [diagram](docs/architecture.svg). API Gateway requires `x-api-key` on the GET route, with a usage plan of 2 requests/sec, burst 5, and 1000 requests/day. Limits are best effort, not a hard cost cap. Lambda has read-only access to its table. DynamoDB uses on-demand capacity and encryption. CloudWatch log retention is 14 days.

## Verification

Local tests cover all four sections, unknown paths, unsupported methods, mocked DynamoDB reads, missing records, database failures and seed operations. The template checker is structural, not an AWS service validator. Actual AWS deployment, API-key enforcement and throttling must be verified in your AWS account.
