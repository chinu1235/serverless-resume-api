# Architecture and implementation report

## Objective
Serve professional resume data using managed AWS services with no server administration.

## Request flow
Client sends GET with x-api-key to API Gateway. Gateway validates the key and applies usage-plan throttling. Lambda validates the requested section against the bundled JSON, performs a single DynamoDB GetItem, and returns JSON. CloudWatch records Lambda logs. The separate seed script reads the same JSON and writes four records to DynamoDB.

## Data model
One partition (`RESUME#PRIMARY`) groups a single resume. Sort keys `personal`, `experience`, `education`, `skills` uniquely identify each section. Payload is a JSON string, preserving arrays and objects. Direct key lookup avoids table scans in the request path. On-demand billing suits a low-volume API.

## Security and efficiency
Read-only Lambda IAM policy scoped to the table, HTTPS gateway endpoint, API key and usage plan, encrypted table, generic errors, bounded log retention. API keys are not a substitute for identity-based authentication; use IAM or an authorizer for private data. No private data or credentials should be committed. Local mode is for demonstration only.

## Testing and limitations
Unit tests mock DynamoDB and verify handler responses and seeding. Structural template checks do not prove successful AWS deployment. Live integration, permissions, key enforcement and throttling require a sandbox account. No real work history is fabricated.
