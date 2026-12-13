# AWS deployment and verification

Use a sandbox account. Install AWS CLI v2 and AWS SAM CLI. Configure an authorized AWS profile and region; verify with `aws sts get-caller-identity`. Charges may apply. Commands below use Windows CMD; replace uppercase placeholders with actual values. Never commit credentials or API keys.

## Deploy

```cmd
sam validate
sam build
sam deploy --guided
```

Choose stack name `serverless-resume-api`, your region, allow SAM to create IAM roles, and confirm changes. SAM packages the source and deploys the CloudFormation stack including the DynamoDB table, REST API, Lambda, API key and usage plan. If prompted about authorization, note that the API requires a usage-plan key but does not implement IAM or user authentication.

```cmd
aws cloudformation describe-stacks --stack-name serverless-resume-api --region REGION --query "Stacks[0].Outputs" --output table
```

Copy TableName and ApiUrl. Populate the table (the deployer needs PutItem permission):

```cmd
python scripts/seed.py --table TABLE_NAME --region REGION
aws dynamodb describe-table --table-name TABLE_NAME --region REGION
aws dynamodb scan --table-name TABLE_NAME --region REGION --select COUNT
```

Expect four items. To update data, edit JSON, rebuild/redeploy if section definitions change, and rerun seed. The seed overwrites the four section records.

## Retrieve the generated API key

In AWS Console, open API Gateway > Usage plans, locate the plan created by the stack, then inspect its associated API key. Copy its value privately. Alternatively use CLI `aws apigateway get-usage-plans --region REGION`, then `aws apigateway get-usage-plan-keys --usage-plan-id PLAN_ID --region REGION`, then `aws apigateway get-api-key --api-key KEY_ID --include-value --region REGION`. Do not share command output containing the key.

## Smoke tests

```cmd
curl -i API_URL/resume/personal
curl -i -H "x-api-key: YOUR_KEY" API_URL/resume/personal
curl -i -H "x-api-key: YOUR_KEY" API_URL/resume/experience
curl -i -H "x-api-key: YOUR_KEY" API_URL/resume/education
curl -i -H "x-api-key: YOUR_KEY" API_URL/resume/skills
curl -i -H "x-api-key: YOUR_KEY" API_URL/resume/unknown
```

Expect 403 without key, 200 for each valid section, and 404 for unknown section. Verify throttling by sending a small burst of concurrent requests; 429 may occur, but usage-plan limits are best effort. Inspect Lambda logs in CloudWatch for errors. Capture sanitized screenshots of API Gateway routes, usage plan, DynamoDB items and successful responses for submission.

## Cleanup

```cmd
sam delete --stack-name serverless-resume-api --region REGION
```

Confirm deletion in CloudFormation and check for remaining packaging artifacts or log groups. Do not delete unrelated resources.
