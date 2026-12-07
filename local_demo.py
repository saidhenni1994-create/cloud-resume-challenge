"""Local portfolio and visitor counter served with Moto."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path

import boto3
from moto import mock_aws

from backend.counter import handler


class DemoHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/views":
            self.send_error(404)
            return
        response = handler({}, None)
        self.send_response(response["statusCode"])
        for name, value in response["headers"].items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(response["body"].encode())


if __name__ == "__main__":
    os.environ["COUNTER_TABLE"] = "local-demo"
    os.environ["AWS_DEFAULT_REGION"] = "us-east-1"
    with mock_aws():
        boto3.resource("dynamodb").create_table(
            TableName="local-demo",
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        serve = partial(DemoHandler, directory=Path(__file__).parent / "site")
        with HTTPServer(("127.0.0.1", 3000), serve) as server:
            server.serve_forever()
