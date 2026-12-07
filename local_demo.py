"""Local portfolio and visitor counter served with Moto."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path

import boto3
from moto import mock_aws

from backend.counter import handler


class DemoHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/counter-demo":
            return super().do_GET()
        page = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Local page-view counter</title><link rel="stylesheet" href="style.css">
<main class="wrap"><p><a href="/">Back to portfolio</a></p>
<h1>Page-view counter</h1><p>Local demo backed by Moto DynamoDB. Each request adds one view.</p>
<button class="button" type="button">Record a view</button>
<p role="status" aria-live="polite">Recording first view…</p></main>
<script>
  const status = document.querySelector('[role="status"]');
  const button = document.querySelector('button');
  async function recordView() {
    button.disabled = true;
    try {
      const response = await fetch('/views', {method: 'POST'});
      if (!response.ok) throw new Error('Counter unavailable');
      const data = await response.json();
      status.textContent = 'Recorded views: ' + data.views;
    } catch {
      status.textContent = 'The local counter is unavailable. Try again.';
    } finally {
      button.disabled = false;
    }
  }
  button.addEventListener('click', recordView);
  recordView();
</script></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())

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
