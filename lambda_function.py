import json
import os
from pathlib import Path
import subprocess

import boto3


def lambda_handler(event, context):
    script = Path(__file__).with_name("login_re_net.sh")
    try:
        output = subprocess.check_output(["/bin/bash", str(script)])
        result = json.loads(output)
    except (OSError, subprocess.CalledProcessError, ValueError):
        result = None

    if isinstance(result, dict) and result.get("result") is True:
        return {"result": True}

    return boto3.client("sns").publish(
        TopicArn=os.environ["TOPIC_ARN"],
        Message="False",
        Subject="Login Re Net Result",
    )
