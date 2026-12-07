"""API Gateway HTTP API handler for an atomic page-view counter."""
import json
import logging
import os

import boto3
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)


def handler(event, context):
    try:
        table = boto3.resource("dynamodb").Table(os.environ["COUNTER_TABLE"])
        result = table.update_item(
            Key={"id": "portfolio"},
            UpdateExpression="ADD #views :one",
            ExpressionAttributeNames={"#views": "views"},
            ExpressionAttributeValues={":one": 1},
            ReturnValues="UPDATED_NEW",
        )
        status, body = 200, {"views": int(result["Attributes"]["views"])}
    except (BotoCoreError, ClientError):
        logger.exception("DynamoDB counter update failed")
        status, body = 503, {"error": "Counter unavailable"}
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json", "Cache-Control": "no-store"},
        "body": json.dumps(body),
    }
