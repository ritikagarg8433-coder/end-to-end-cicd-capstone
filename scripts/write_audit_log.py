import os
from datetime import datetime, timezone

import boto3


def required_env(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def main():
    region = required_env("AWS_REGION")
    table_name = required_env("AUDIT_TABLE_NAME")

    commit_sha = required_env("COMMIT_SHA")
    deployer = required_env("DEPLOYER")
    deployment_status = required_env("DEPLOYMENT_STATUS")

    run_id = required_env("WORKFLOW_RUN_ID")
    attempt = required_env("WORKFLOW_ATTEMPT")

    duration_text = required_env("BUILD_DURATION_SECONDS")

    try:
        duration = int(duration_text)
        if duration < 0:
            raise ValueError
    except ValueError:
        raise ValueError(
            "BUILD_DURATION_SECONDS must be a non-negative integer"
        )

    if deployment_status not in ("SUCCESS", "FAILED"):
        raise ValueError("Deployment status must be SUCCESS or FAILED")

    deployment_id = f"{run_id}-{attempt}"

    audit_record = {
        "deployment_id": deployment_id,
        "commit_sha": commit_sha,
        "deployer": deployer,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "build_duration_seconds": duration,
        "deployment_status": deployment_status,
        "workflow_run_id": run_id,
        "workflow_attempt": attempt,
        "audit_source": "standalone-workflow-dispatch-simulation"
    }

    dynamodb = boto3.resource("dynamodb", region_name=region)
    table = dynamodb.Table(table_name)

    table.put_item(
        Item=audit_record,
        ConditionExpression="attribute_not_exists(deployment_id)"
    )

    print("Audit record successfully saved.")
    print(f"Deployment ID: {deployment_id}")
    print(f"Commit SHA: {commit_sha}")
    print(f"Deployer: {deployer}")
    print(f"Status: {deployment_status}")
    print(f"Build duration: {duration} seconds")


if __name__ == "__main__":
    main()
