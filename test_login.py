"""Run the handler and shell with local stand-ins for curl and SNS."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs

with patch.dict(sys.modules, {"boto3": Mock()}):
    import lambda_function


class LoginTest(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.client.publish.return_value = {"MessageId": "offline"}
        sns = patch.object(lambda_function.boto3, "client", return_value=self.client)
        sns.start()
        self.addCleanup(sns.stop)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "python3").symlink_to(sys.executable)
        self.body = root / "body"
        curl = root / "curl"
        curl.write_text(
            """#!/bin/bash
[[ " $* " == *" --data-binary @- "* ]] || exit 2
[[ "$*" != *"$MAIL"* && "$*" != *"$PASSWORD"* ]] || exit 3
printf '%s' "$(</dev/stdin)" > "$BODY"
printf '%s' "$RESPONSE"
exit "$STATUS"
""",
            encoding="utf-8",
        )
        curl.chmod(0o700)
        env = patch.dict(os.environ, {
            "PATH": str(root),
            "MAIL": "example+test@example.invalid",
            "PASSWORD": "a&b=c+% /?あ",
            "TOPIC_ARN": "offline",
            "BODY": str(self.body),
            "STATUS": "0",
            "RESPONSE": "",
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)

    def assert_notification(self):
        self.assertEqual(lambda_function.lambda_handler({}, None), {"MessageId": "offline"})
        self.client.publish.assert_called_once_with(
            TopicArn="offline", Message="False", Subject="Login Re Net Result"
        )

    def test_markers_and_form_values(self):
        for marker in ("ログインボーナス", "ログアウト"):
            with self.subTest(marker=marker):
                os.environ["RESPONSE"] = marker
                self.assertEqual(lambda_function.lambda_handler({}, None), {"result": True})
                self.client.publish.assert_not_called()
                form = parse_qs(self.body.read_text(), keep_blank_values=True)
                self.assertEqual(form["id"], [os.environ["MAIL"]])
                self.assertEqual(form["pass"], [os.environ["PASSWORD"]])
                self.assertEqual(form["lang"], ["ja"])
                self.assertEqual(form["state"], [""])

    def test_transfer_error_overrides_partial_response(self):
        os.environ.update(STATUS="6", RESPONSE="ログアウト")
        self.assert_notification()
        self.assertTrue(self.body.exists())

    def test_missing_marker(self):
        os.environ["RESPONSE"] = "unexpected page"
        self.assert_notification()
        self.assertTrue(self.body.exists())

    def test_unusable_results(self):
        for output in (b"", b"not JSON", b"[]", b"{}", b'{"result":false}', b'{"result":"true"}'):
            with self.subTest(output=output), patch.object(subprocess, "check_output", return_value=output):
                self.client.reset_mock()
                self.assert_notification()

    def test_script_cannot_start(self):
        with patch.object(subprocess, "check_output", side_effect=OSError):
            self.assert_notification()

    def test_publish_failure_is_visible(self):
        self.client.publish.side_effect = RuntimeError("publish failed")
        with self.assertRaisesRegex(RuntimeError, "publish failed"):
            lambda_function.lambda_handler({}, None)
