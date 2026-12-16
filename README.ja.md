# loginReNet

[English](README.md)

## 環境変数

| 名前 | 用途 |
| --- | --- |
| `MAIL` | ログインに使うメールアドレス |
| `PASSWORD` | 平文で渡すアカウントのパスワード |
| `TOPIC_ARN` | エラーを通知する Amazon SNS トピックの識別子（Amazon リソースネーム） |

認証情報を Git に登録しない。

値はそのまま渡す。スクリプトが Python 3 でフォーム用に変換する。通信の失敗、成功を示す表示がないページ、スクリプトの不正な応答は SNS で通知する。

## オフラインテスト

Bash と Python 3 がある環境で `python3 -m unittest -v` を実行する。テストでは curl と SNS を手元の代役に置き換える。
