# loginReNet

[日本語](README.ja.md)

## Environment variables

| Name | Purpose |
| --- | --- |
| `MAIL` | Email address used to sign in |
| `PASSWORD` | Account password, supplied as plain text |
| `TOPIC_ARN` | Amazon Resource Name of the Amazon SNS topic for error notifications |

Keep account credentials out of version control.

Supply the original values. The script uses Python 3 to form-encode them. A failed request, an unrecognized page or an invalid script result triggers an SNS notification.

## Offline tests

Run `python3 -m unittest -v` with Bash and Python 3. The tests replace curl and SNS locally.
