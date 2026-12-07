import json
import os
import unittest
from unittest.mock import patch

import boto3
from moto import mock_aws

from backend.counter import handler


@mock_aws
class CounterTests(unittest.TestCase):
    @patch.dict(os.environ, {"COUNTER_TABLE": "test-counter"})
    def test_atomic_increments(self):
        boto3.resource("dynamodb").create_table(
            TableName="test-counter",
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        results = [handler({}, None) for _ in range(8)]
        self.assertEqual({r["statusCode"] for r in results}, {200})
        self.assertEqual(sorted(json.loads(r["body"])["views"] for r in results), list(range(1, 9)))

    @patch.dict(os.environ, {"COUNTER_TABLE": "missing"})
    def test_backend_failure(self):
        with self.assertLogs("backend.counter", level="ERROR"):
            result = handler({}, None)
        self.assertEqual(result["statusCode"], 503)
        self.assertEqual(json.loads(result["body"]), {"error": "Counter unavailable"})
