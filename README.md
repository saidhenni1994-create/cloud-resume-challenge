# Cloud Resume Challenge

Responsive recruiter portfolio and a serverless page-view counter. The static portfolio is publicly hosted on ChatGPT Sites. [Open the live portfolio](https://said-henni-cloud.said-henni1994.chatgpt.site). The counter is exercised locally against Moto. The AWS SAM template describes a reference architecture and has never been deployed.

## Architecture

```mermaid
flowchart LR
  Reader --> Pages[GitHub Pages portfolio]
  LocalBrowser[Local demo client] --> Adapter[Local HTTP adapter]
  Adapter --> Function[Lambda handler]
  Function --> Moto[Local Moto DynamoDB]
  subgraph AWS reference
    CDN[CloudFront] --> S3[Private S3 bucket]
    Gateway[API Gateway POST /views] --> Lambda[Lambda]
    Lambda --> DDB[DynamoDB atomic ADD]
  end
```

## Run locally

Use Python 3.12.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-test.txt
AWS_DEFAULT_REGION=us-east-1 AWS_EC2_METADATA_DISABLED=true python -m unittest discover -s tests -v
python local_demo.py
```

Open http://127.0.0.1:3000/ for the portfolio or http://127.0.0.1:3000/counter-demo for the interactive counter. From another terminal, run `curl -X POST http://127.0.0.1:3000/views` twice to see the counter increase. The demo resets on restart. GitHub Actions runs the tests on pushes and pull requests.

## Security and troubleshooting

The reference IAM role can update only the counter table. CloudFront uses origin access control with a private S3 bucket. The API has route throttling and does not expose exceptions to visitors. The count represents requests made to the endpoint. Retries and automated calls can increase it.

If the counter returns 503, check the application log, table name, AWS region, and IAM action in the reference design. If the page has no styling, verify that the relative CSS URL resolves from the GitHub Pages project path.

## Publishing

The live site serves the files in `site/`. The Pages workflow publishes these files after GitHub Pages is enabled with GitHub Actions as its source. It runs automatically on changes to the site or publishing workflow on `main` and supports a manual first run. Both paths serve static files and require no AWS account.
