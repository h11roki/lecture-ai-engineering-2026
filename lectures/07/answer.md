# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`E10SCMAQ8ZKN4O`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`（本文は `{"message":"Unauthorized"}`）
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-07T06:23:02.645000+00:00 2026/12/07/[$LATEST]64fff6aba75646f8afeded8ba211f199 Using model: us.amazon.nova-lite-v1:0
2026-12-07T06:23:03.314000+00:00 2026/12/07/[$LATEST]64fff6aba75646f8afeded8ba211f199 Bedrock response: {"output": {"message": {"content": [{"text": "Terraformはインフラストラクチャをコードとして記述し、バージョン管理や自動化を行うためのクラウドネイティブツールです。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 7, "outputTokens": 31, "totalTokens": 38, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-07T06:23:03.326000+00:00 2026/12/07/[$LATEST]64fff6aba75646f8afeded8ba211f199 REPORT RequestId: f0675669-7965-4652-9a4b-f07815890e90	Duration: 2412.91 ms	Billed Duration: 2743 ms	Memory Size: 128 MB	Max Memory Used: 90 MB	Init Duration: 330.01 ms
```

- 気づき・疑問：
  - Codespaces ではなく手元の Mac で行った（Terraform 1.17.2、AWS CLI 2.35.7、Node 24.17.0）。ほかの AWS アカウントのプロファイルも入っているので、すべてのコマンドで `AWS_PROFILE=lecture-practical-ai-engineering` を付け、`terraform.tfvars` の `allowed_account_ids` にも自分のアカウント ID を書いた。別のアカウントで実行しても、Terraform がエラーで止まる
  - SSO のログインは、アクセスポータルにサインインしただけでは終わらなかった。コードの画面で「アクセスを許可」まで押して、はじめて `aws sso login` が終わる。1 回目はそこで止まり、コードの期限（約 10 分）が近づいたので出し直した
  - 自分のアカウントの Bedrock がそのまま使えた。ログに `Switching to the shared Bedrock role` の行は出ず、共有の Bedrock には切り替わっていない
  - plan の `aws_iam_role_policy.chat_lambda_bedrock` では、`bedrock:InvokeModel` の `Resource` が `"*"` で、どのモデルでも呼べる権限になっている。「指定したモデル以外は使わない」はルールで守るだけで、権限では止まらない。モデルの ARN に絞れば権限で止められるが、推論プロファイル（`us.`）は複数のリージョンのモデルに振り分けるので、それぞれの ARN を許す必要がありそう
  - STEP 3 の手順 5 の `sed` は 12 桁の数字をすべて `<ACCOUNT_ID>` に置き換えるので、運営のアカウントにある共有の Bedrock のロールも `<ACCOUNT_ID>` になる。自分のアカウントのロールのように読めてしまう
  - 最初の質問は 2,413 ms で、うち `Init Duration: 330.01 ms` がコールドスタート（実行環境の起動）だった。続けて Lambda を直接 2 回呼ぶと、499 ms と 552 ms だった
  - ログイン前の `curl` の 401 は API Gateway が返していて、Lambda のログにはその時刻の行が無い。Lambda は呼ばれていない

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：基礎・実装・発展1・発展2（2-1 と 2-2）
- やったこと：演習の STEP 1〜5 を、手元の Mac から講座の AWS アカウントに対して行った。基礎の記録（公開範囲は実際に試して確かめた）、実装（応答の指示を 1 行足して前後を比べ、元に戻した）、発展1（Gemini API に接続し、元に戻した）、発展2-1（エイリアス化、10% のカナリア、切り替え、切り戻し、CLI での切り戻しとずれの解消）、発展2-2（AI が回答の切れる Green を出し、人が 3 か所で承認して切り戻した）
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：

動作（STEP 5 で画面から送った質問）

| 項目 | 値 |
|---|---|
| 時刻 | 2026-12-07 15:23（日本時間。ログは UTC で 06:23） |
| 質問 | `Terraformを一文で説明して` |
| 使ったモデル | `us.amazon.nova-lite-v1:0`（自分のアカウントの Bedrock） |
| トークン数 | 入力 7、出力 31（`stopReason` は `end_turn`） |
| 実行時間 | 2,412.91 ms（うちコールドスタート 330.01 ms）。メモリは 128 MB のうち 90 MB を使用 |

公開範囲（実際に試して確かめた）

| 入口 | 誰が使えるか | 確かめたこと |
|---|---|---|
| 画面の URL（CloudFront） | URL を知っている人なら誰でも、画面のファイル（HTML・JS・CSS）を読める | `curl` で `/` と `/config.js` が 200 |
| 画面ファイルの S3 バケット | CloudFront だけ（直接は読めない） | S3 の URL で `index.html` を取ると 403 |
| チャット API（`POST /chat`） | ログインして Cognito のトークンを持つ人だけ | トークン無しの `curl` は 401。Lambda は呼ばれない |
| サインアップ | 誰もできない。ユーザーは `allowed_emails` のアドレス 1 件だけ | 登録されていないアドレスで `sign-up` を呼ぶと `NotAuthorizedException: SignUp is not permitted for this user pool` |
| Lambda・ログ・Bedrock | このアカウントの AWS の権限を持つ人だけ | `aws lambda invoke` で直接呼べるのは、SSO でログインした自分のロール |

ログインしないとできないこと：質問を送って回答を受け取ること（＝ Bedrock を使うこと）。画面の見た目と、API の URL や Cognito のクライアント ID（`config.js` に入っている）は、URL を知っていれば見える。秘密ではない値だが、URL は人に教えない。

構成（`terraform state list` のリソースを、「演習で作るアプリ」の表の役割に当てはめた）

| 役割 | リソース |
|---|---|
| 画面の配信（CDN） | `aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website`（CloudFront だけが S3 を読む設定） |
| 画面ファイルの保存 | `aws_s3_bucket.website`、`aws_s3_bucket_public_access_block.website`、`aws_s3_bucket_policy.website`、`aws_s3_bucket_cors_configuration.website`、`aws_s3_object.index_html`・`config_js`・`frontend["assets/…"]`（2 件） |
| 利用者の認証 | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]` |
| API の入口 | `aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_resource.chat`、`aws_api_gateway_authorizer.cognito`、`aws_api_gateway_method.chat_post`、`aws_api_gateway_integration.chat_post`、`aws_api_gateway_deployment.chatbot`、`aws_api_gateway_stage.prod`、CORS 用の `options` の 4 種 × 2 件、`aws_api_gateway_gateway_response.cors`（2 件） |
| アプリの処理 | `aws_lambda_function.chat`、`aws_lambda_permission.api_gateway`（API Gateway から呼ぶ許可）、`aws_iam_role.chat_lambda`、`aws_iam_role_policy_attachment.chat_lambda_basic` |
| 回答の生成 | `aws_iam_role_policy.chat_lambda_bedrock`（Bedrock を呼ぶ権限。Bedrock 自体は作らずに使う） |
| ログ | `aws_cloudwatch_log_group.chat_lambda`（保持 7 日） |
| state の保存 | Terraform の管理外。`setup-state-bucket.sh` が作った S3 バケット（公開禁止・バージョニング・暗号化） |

月額試算（無料利用枠を引く前）

- 前提：利用者 100 人 × 1 日 10 回 × 20 日 = 月 20,000 回の質問
- 単価：Amazon Nova Lite（us-east-1、オンデマンド）は入力 $0.06・出力 $0.24（100 万トークンあたり）。2026-12-07 に AWS の料金 API（`aws pricing get-products`、`USE1-NovaLite-input-tokens` が 1K トークンあたり $0.00006、`USE1-NovaLite-output-tokens` が $0.00024）で確かめた。講義資料の値と同じ

| 使い方 | 1 回の入力 | 1 回の出力 | 推論の月額 |
|---|---|---|---|
| A：1 問ずつ聞く（STEP 5 の実測） | 7 | 31 | 20,000 ×（7 × 0.06 ＋ 31 × 0.24）÷ 100 万 ＝ **約 $0.16** |
| B：1 回の会話で 5 往復する（前の会話が入力に積み上がる。入力は 7・45・83・121・159 で平均 83） | 83 | 31 | 20,000 ×（83 × 0.06 ＋ 31 × 0.24）÷ 100 万 ＝ **約 $0.25** |
| C：上限まで使う（4,000 字 × 21 件の入力、出力は `maxTokens` の 512。実測の 1 トークン ≒ 2 字で換算） | 約 41,000 | 512 | 20,000 ×（41,000 × 0.06 ＋ 512 × 0.24）÷ 100 万 ＝ **約 $52** |

推論のほかの課金対象（A の 20,000 回、料金 API の単価で計算）：Lambda は 1 回 1 秒 × 0.125 GB として約 $0.05（$0.0000166667/GB 秒と $0.20/100 万リクエスト）、API Gateway（REST）は約 $0.07（$3.50/100 万リクエスト）。CloudFront・S3・CloudWatch Logs・state のバケットは、この利用量では数セント以下と見て、単価は確かめていない。

- AI ツールを使った箇所と、自分で確かめた範囲：
  - AI（Claude Code）が行ったこと：基礎から発展2 までのコマンドの実行、plan の読み取り、コードと Terraform の変更、ログの集計、料金 API での単価の確認、この answer.md の下書き。2-1 も、自分の手ではなく、AI が止まらずに進めた
  - 自分で行ったこと：講座の AWS アカウントへのログインの許可（ブラウザ）、画面へのログインと質問（STEP 5）、Gemini の API キーの Secrets Manager への保存（AI の自動の判定が、キーを外部に送る操作を止めたため、自分のターミナルで実行した）、2-2 の 3 か所の承認（報告の表と plan の要点を読んで判断した）
  - 自分で確かめた範囲は、画面での回答と、2-2 で AI が示した報告・plan の要点・回答の例まで。ほかの plan やログは、AI が読んで要約したものを読んだ
- 気づき・疑問：
  - plan を読む習慣が、そのまま安全装置になった。各段階で「件数」と「削除・置き換えがあるか」を先に見ると、エイリアス化のときの置き換え（API Gateway のデプロイと許可）が、問題の無い置き換えだと説明できた
  - 費用の上限は、コードの入力の上限（4,000 字 × 20 件の履歴）で決まっていた。予算の通知だけでは止まらないので、入力と出力の上限を持つことが、費用の制御になる
  - AI のエージェント（自分が使った Claude Code）にも、許可の自動の判定があり、ブランチ名を CLAUDE.md の決まりに合わせさせたり、API キーを外部に送る操作を止めたりした。そのおかげで、秘密を扱う操作は人の手に戻った。2-2 のように「人が承認する場所」をあらかじめ決めておくと、AI に任せる範囲が分かりやすい

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`simplechat/lambda/index.py` の Bedrock へのリクエストに、応答の指示（system プロンプト）を 1 行足した。受講者向けのチャットなので、初めて聞く人にも分かるように、たとえを交えて答えさせたかった

```diff
         request_payload = {
+            "system": [{"text": "あなたは AI エンジニアリング講座の受講者を助けるアシスタントです。初めて聞く人にも分かるよう、日本語で、身近なたとえを1つ添えて答えてください。"}],
             "messages": bedrock_messages,
```

- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`。変わるのは `aws_lambda_function.chat` の `source_code_hash`（`"brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0=" -> "SUFHxOfxQRu6lVvnQY2/M/CdRppxKwMTE/kqDVvUf0I="`）と `last_modified` だけで、置き換えや削除は無かった。apply は `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`
- 変更の前後の結果（同じ質問での違い）：`Terraformを一文で説明して` を、Lambda に直接（`aws lambda invoke`）2 回ずつ送った

| | 回答 | 入力 | 出力 | 実行時間 |
|---|---|---|---|---|
| 変更前 1 | Terraformは、インフラストラクチャをコードとして管理・展開するためのオープンソースツールです。 | 7 | 21 | 499 ms |
| 変更前 2 | Terraformは、インフラストラクチャをコードとして管理し、複数のクラウドサービスやオンプレミス環境で一貫性のある環境を自動的に作成・管理するためのツールです。 | 7 | 42 | 552 ms |
| 変更後 1 | Terraformは、クラウドサービスやデータセンターなどのインフラを自動的に管理・運用するためのツールです。これは、ビルド環境をコードとして管理し、（中略）例えば、レシピに従って料理を作るような感覚で、インフラを自動化して運用することができるのです。 | 56 | 83 | 2,831 ms（コールドスタート 340 ms を含む） |
| 変更後 2 | Terraformは、クラウドサービスやデータセンターなどのインフラを自動化で管理するためのツールです。まるで、クラウド上の「ビルディングブロック」を（中略）例えば、レシピのように書かれた構成ファイルを用いて、（中略）自動的に生成、変更、削除することができるのです。 | 56 | 98 | 865 ms |

  - 変更後は 2 回とも「レシピ」のたとえが付いた。一方で、質問の「一文で」は守られず、3 文になった。system プロンプトの「たとえを添える」と、利用者の「一文で」がぶつかり、system プロンプトが勝った
  - system プロンプトの分（49 トークン）だけ入力が毎回増え、回答も長くなった。1 回あたりの推論の料金は、変更前の約 $0.0000079（入力 7・出力 31）から約 $0.000025（入力 56・出力 90）へ、約 3 倍になる
  - コードを変えると、新しい実行環境で動く（ログストリームの名前が変わり、最初の 1 回はコールドスタート）
- 戻し方と、戻した結果：`git restore simplechat/lambda/index.py` で戻し、`terraform plan -out=day7.tfplan` で `source_code_hash` が最初のデプロイと同じ `"brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="` に戻ること（`Plan: 0 to add, 1 to change, 0 to destroy.`）を確かめてから適用した。同じ質問への回答は「Terraformは、インフラストラクチャをコードとして管理・展開するオープンソースツールです。」の一文に戻った

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：A の外部の LLM API。Gemini API の `gemini-3.5-flash-lite`（`terraform.tfvars` の `model_id` で渡した）。変更はコミット `bbed70a` に残し、次のコミットで戻した
- API の仕様（認証・リクエストとレスポンスの形）：先に `curl` で最小の 1 リクエストを通してから書き換えた

| 項目 | Bedrock（Nova、元のコード） | Gemini API（書き換えたコード） |
|---|---|---|
| 呼び出し先 | `bedrock_client.invoke_model(modelId=...)` | `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`（`urllib.request`。待ち時間の上限は 25 秒） |
| 認証 | Lambda の実行ロール（IAM） | ヘッダー `x-goog-api-key` |
| 会話の履歴 | `messages`、役割は `user`・`assistant` | `contents`、役割は `user`・`model`（Gemini に送るときだけ `assistant` を `model` に変える） |
| 発言の本文 | `"content": [{"text": ...}]` | `"parts": [{"text": ...}]` |
| 生成の設定 | `inferenceConfig`（`maxTokens: 512` など） | `generationConfig`（`maxOutputTokens: 512`、`temperature: 0.7`、`topP: 0.9`） |
| 回答 | `output.message.content[0].text` | `candidates[0].content.parts[].text`（`thought` の部分は除いてつなぐ）。終わり方は `finishReason` |
| トークン数 | `usage` | `usageMetadata`（`promptTokenCount`・`candidatesTokenCount`） |

  - `curl` で「桃太郎の話を3行で教えて」と送ると、回答は 1 行（入力 9・出力 37 トークン）だった。`parts` には本文のほかに `thoughtSignature`（考えた内容の署名）が付いていた
- API キーの渡し方：Terraform を通さず、自分で AWS CLI の `aws secretsmanager create-secret --name simplechat/gemini-api-key --secret-string "$GEMINI_API_KEY"` で保存した（キーの値は画面にもファイルにも出していない）。`lambda.tf` では、`data "aws_secretsmanager_secret"` で名前から探して ARN だけを Lambda の環境変数 `GEMINI_API_KEY_SECRET_ARN` に渡し、このシークレットだけを読める `secretsmanager:GetSecretValue` の権限を、別のロールポリシー `aws_iam_role_policy.chat_lambda_gemini_api_key` で足した。`index.py` は最初の呼び出しで 1 回だけキーを読み、グローバル変数に入れて使い回す。plan は `Plan: 1 to add, 1 to change, 0 to destroy.`（権限の作成と、Lambda の `source_code_hash`・`MODEL_ID`・`GEMINI_API_KEY_SECRET_ARN` の更新）で、plan にも state にもキーの値は出ない
- 観測した失敗と、その原因・修正の根拠：Lambda に組み込んでからは失敗しなかった。その前に、`curl` でわざと間違えて、失敗の形を確かめた

| 試したこと | 結果 | 分かったこと・コードへの反映 |
|---|---|---|
| 誤った API キーを送る | `HTTP 400`、`"status": "INVALID_ARGUMENT"`、`"reason": "API_KEY_INVALID"`、`"message": "API key not valid. Please pass a valid API key."` | 認証の失敗でも 401・403 ではなく 400 が返る。problem.md の表（認証は 401・403、入力は 400・422）だけでは入力の誤りと区別できない。そこで、HTTP のエラーは状態コードと本文（先頭 500 字）をログに書くようにした |
| 会話の履歴の役割を `assistant` のまま送る | 400 にならず `HTTP 200` で回答が返った | ドキュメントでは役割は `user` と `model`。今は受け入れられても、黙って受け入れる挙動に頼ると、いつか 400 になったり、履歴を別の意味に取られたりするかもしれない。仕様どおり `model` に変えて送る |

  - 待ち時間は、Gemini の呼び出しを 25 秒で打ち切るようにした。API Gateway の 29 秒・Lambda の 30 秒より先に切れるので、利用者には 500 が返り、ログには理由が残る
  - レート制限（429）は、この回数（正しいキーで `curl` から 2 回、Lambda から 3 回）では起きなかった
- 動作の結果（Lambda のログなど）：

```text
2026-12-07T06:42:42.542000+00:00 2026/12/07/[$LATEST]25844ec53b1942fd84cf660e6f8f4151 Using model: gemini-3.5-flash-lite
2026-12-07T06:42:43.835000+00:00 2026/12/07/[$LATEST]25844ec53b1942fd84cf660e6f8f4151 Gemini response: {"finishReason": "STOP", "usageMetadata": {"promptTokenCount": 8, "candidatesTokenCount": 31, "totalTokenCount": 39, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 8}], "serviceTier": "standard"}, "text": "Terraformとは、クラウド上のインフラ構成をコードで記述し、人間が手動で行うことなく自動で構築・管理できるツールです。"}
2026-12-07T06:42:43.842000+00:00 2026/12/07/[$LATEST]25844ec53b1942fd84cf660e6f8f4151 REPORT RequestId: 04947dbf-d7ef-49af-bbfc-ea4120ab1c12	Duration: 2936.38 ms	Billed Duration: 3202 ms	Memory Size: 128 MB	Max Memory Used: 92 MB	Init Duration: 265.38 ms
2026-12-07T06:42:45.478000+00:00 2026/12/07/[$LATEST]25844ec53b1942fd84cf660e6f8f4151 Gemini response: {"finishReason": "STOP", "usageMetadata": {"promptTokenCount": 8, "candidatesTokenCount": 25, "totalTokenCount": 33, "promptTokensDetails": [{"modality": "TEXT", "tokenCount": 8}], "serviceTier": "standard"}, "text": "Terraformとは、クラウド上のインフラ構成をコードで記述し、一元管理・自動化するためのツールです。"}
2026-12-07T06:42:45.480000+00:00 2026/12/07/[$LATEST]25844ec53b1942fd84cf660e6f8f4151 REPORT RequestId: 6bcd5783-e0cc-404f-86ef-4419f4c1106f	Duration: 590.63 ms	Billed Duration: 591 ms	Memory Size: 128 MB	Max Memory Used: 92 MB
```

  - 1 回目は 2,936 ms（コールドスタート 265 ms と、Secrets Manager からキーを読む時間を含む）、2 回目は 591 ms。Nova Lite（実装のときの変更前で 499〜552 ms）と同じくらい
  - 続けて、前の会話（`user`・`assistant` の 1 往復）を付けて「それを使うと何がうれしいの？一文で」と送ると、「インフラの構築や変更をコードで管理できるため、手作業によるミスを防ぎ、短時間で再現性高く同じ環境を作れるようになります。」と、前の会話を踏まえて答えた（入力は 48 トークンに増えた）
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：`git revert` で `index.py` と `lambda.tf` を戻し（コミット `a177989`）、`terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` に書き直した。plan は `Plan: 0 to add, 1 to change, 1 to destroy.`（Gemini の権限の削除と、Lambda の `source_code_hash` が最初の `"brxEaw…"` に戻り、`GEMINI_API_KEY_SECRET_ARN` が消え、`MODEL_ID` が戻る）。適用後のログは `Using model: us.amazon.nova-lite-v1:0`。シークレットは残っているので、片付けで削除する

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：次の 3 つがすべて満たされたら切り替える。1 つでも外れたら切り戻す
  1. Green にエラーが 0 件（`aws lambda invoke` の結果がすべて 200 で、ログに `Error:` の行が無い）
  2. Green の応答時間（`REPORT` の `Duration`。コールドスタートの行は除く）の中央値が、Blue の 2 倍以下
  3. Green の回答が質問（`Hello`）に沿っていて、途中で切れていない（ログの `stopReason` が `end_turn`）
  - Green が 3 件未満なら、判断せずに 30 回を追加で呼ぶ
- 2-1 Green の変更：`terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` から `"us.amazon.nova-micro-v1:0"` に変えた（1 か所だけ。コードは変えない）
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：

| 段階 | plan の最後の行 | 変わったもの |
|---|---|---|
| エイリアス化（コミット `d6b0ab3`） | `Plan: 3 to add, 3 to change, 2 to destroy.` | エイリアス `live` の作成、API Gateway の呼び出し先（`uri`）の付け替え、Lambda の `publish = false -> true`、許可（`qualifier = "live"` が付くので置き換え）とデプロイの置き換え。最初のバージョンは `1` |
| カナリア（10%） | `Plan: 0 to add, 2 to change, 0 to destroy.` | Lambda の `MODEL_ID`（`nova-lite -> nova-micro`）と新しいバージョン `2`、エイリアスの `routing_config` の追加。適用後の `get-alias` は `{"FunctionVersion": "1", "AdditionalVersionWeights": {"2": 0.1}}` |
| 切り替え | `Plan: 0 to add, 1 to change, 0 to destroy.` | エイリアスの `function_version = "1" -> "2"` と `routing_config` の削除 |
| 切り戻し | `Plan: 0 to add, 1 to change, 0 to destroy.` | エイリアスの `function_version = "2" -> "1"` |

- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：`live` を `Hello` で 30 回呼ぶと Blue 28・Green 2 だった。Green が 3 件未満なので、基準のとおり 30 回を追加し、Blue 26・Green 4。合計は Blue 54・Green 6（ほかに確認の 1 回が Green）で、すべて 200

| | Blue（バージョン 1） | Green（バージョン 2） |
|---|---|---|
| `Using model:` | `us.amazon.nova-lite-v1:0` | `us.amazon.nova-micro-v1:0` |
| エラー（`Error:` の行） | 0 | 0 |
| `stopReason` | すべて `end_turn` | すべて `end_turn` |
| 応答時間（コールドスタートを除く中央値） | 561 ms（398〜2,420 ms） | 405 ms（333〜525 ms） |
| コールドスタートの呼び出し | 2,814 ms・2,795 ms | 2,480 ms |
| 出力トークン（中央値、範囲） | 52（34〜335） | 40（31〜52） |
| 回答の例 | Hello! How can I assist you today? If you have any questions or need information… | Hello! How can I assist you today? Whether you have questions, need information… |

  - 1 回目の 30 回は、途中で `aws lambda invoke` が応答を待ったまま 10 分以上止まり、ログにも 1 行も出なかった（Lambda まで届いていない）。CLI に待ち時間の上限（`--cli-read-timeout 45`）を付けてやり直すと、すぐ終わった。呼び出す側にも待ち時間の上限が要る
- 2-1 切り替えたか、切り戻したか、その理由：切り替えた。基準の 3 つを満たしたため（Green のエラー 0 件、応答時間の中央値は Blue より短い 405 ms、回答は `Hello` への挨拶で、すべて `end_turn`）。切り替えのあと 10 回呼ぶと、すべてバージョン `2` が答えた。そのあと、練習として手順 6 の切り戻しをした
- 2-1 切り戻しにかかった時間：`terraform apply day7.tfplan` が 8.3 秒（その前の plan を除く）。切り戻したあと 5 回呼ぶと、すべてバージョン `1` が答えた。バージョン `1` は消えずに残っているので、作り直しは要らない
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：`aws lambda update-alias --function-name simplechat-chat --name live --function-version 2` は 1.1 秒で終わった。そのあとの `terraform plan` は `~ function_version = "2" -> "1"` と `Plan: 0 to add, 1 to change, 0 to destroy.` で、実物とコードのずれが出た。このままにすると、次に誰かが apply したときに、CLI での変更が黙って元に戻る。今回は **コードを実物にそろえた**（`terraform.tfvars` の `stable_version` を `"2"` にして、plan が `No changes.`）。Green は基準を満たしていて、手順 6 の切り戻しは練習だった。また、`terraform.tfvars` の `model_id`（nova-micro）とバージョン `2` の設定が一致する。障害を CLI で急いで止めた場合でも、あとでコードをそろえて、コードを正にしておくべきだと思う。逆に、誤った CLI の操作なら、apply で実物をコードに戻す
- 2-2 使った AI と、指示（貼り付け）：VS Code の Claude Code（モデルは Claude Opus 5.5）。指示は、problem.md の例をもとに AI が書き、① の報告と一緒に示されたものを読んで承認した

```text
simplechat の Lambda を、エイリアス live の重み付けで Blue/Green に切り替える作業を手伝ってください。
作業するディレクトリは simplechat/terraform です。手順は lectures/07/problem.md の「2-1」と同じです。

Green の変更：index.py の maxTokens を 16 にする（わざと小さくして、回答が途中で切れる Green にする）
判断の基準：エラーが 0 件、応答時間が Blue の 2 倍を超えない、回答が途中で切れない（ログの stopReason が max_tokens でない）。
Green が 3 件未満なら 30 回を追加する

次のルールを必ず守ってください。
- 次の 3 か所では作業を止めて報告し、私が「承認」と書くまで先に進まない
  1. Green を出す terraform apply の前（plan の結果を報告する）
  2. カナリアの確認のあと（バージョンごとの回数・エラー・応答時間を表にし、切り替えか切り戻しかを、理由とともに提案する）
  3. 切り替え（または切り戻し）の terraform apply の前
- terraform apply には、私が承認した plan のファイルだけを渡す。-auto-approve は使わない
- terraform destroy、terraform state のコマンド、force-unlock、AWS の設定の変更はしない
- 変更してよいファイルは terraform.tfvars と、Green の変更に必要なファイルだけ
- アカウント ID・メールアドレス・トークンを報告に書かない
- 分からないこと、想定と違うことがあれば、推測で進めずに止めて質問する
```

- 2-2 ① デプロイの報告と、自分の判断：報告は「実行先は `allowed_account_ids` と同じアカウント、ロール `Student`、us-east-1。変更は `index.py` の `maxTokens` を 512 から 16 にした 1 行と、`terraform.tfvars` の `canary_weight = 0.1`。plan は `Plan: 0 to add, 2 to change, 0 to destroy.`（`aws_lambda_function.chat` の `source_code_hash` が変わり新しいバージョン `3` ができる、`aws_lambda_alias.live` に `routing_config` が足される）。削除・置き換えは無い」。変わるのが Lambda とエイリアスだけで、削除が無いので **承認** した。適用は `Apply complete! Resources: 0 added, 2 changed, 0 destroyed.`、`get-alias` は `{"FunctionVersion": "2", "AdditionalVersionWeights": {"3": 0.1}}`
- 2-2 ② カナリアの状況の報告と、自分の判断：報告は次の表と「エラー 0 件と応答時間は基準を満たすが、Green は 3 回とも回答が途中で切れていて（`stopReason` が `max_tokens`）、3 つ目の基準を満たさない。回数とエラーだけを数えると合格に見えるが、切り戻すことを提案する」。表と回答の中身（文の途中で切れている）を見て、**切り戻しを承認** した

| | Blue（バージョン 2、maxTokens 512） | Green（バージョン 3、maxTokens 16） |
|---|---|---|
| 回数（30 回中） | 27 | 3 |
| エラー | 0 | 0 |
| 応答時間（コールドスタートを除く中央値） | 396 ms | 339 ms |
| `stopReason` | すべて `end_turn` | 3 回とも `max_tokens` |
| 出力トークン | 中央値 32（31〜54） | 3 回とも 16 |
| 回答の例 | Hello! How can I assist you today? If you have any questions or need information… | Hello! How can I assist you today? Whether you have a question, need |

- 2-2 ③ 切り替えの報告と、自分の判断：報告は「`canary_weight` を 0 に戻した（`stable_version = "2"` のまま）。plan は `Plan: 0 to add, 1 to change, 0 to destroy.` で、変わるのは `aws_lambda_alias.live` の `routing_config`（`"3" = 0.1`）が消えることだけ。Lambda 関数は変わらない」。**承認** した。適用は 8.6 秒で `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`、`get-alias` は `{"FunctionVersion": "2", "RoutingConfig": null}`。続けて 10 回呼ぶと、すべてバージョン `2` で `end_turn` だったので、完了とした
  - Green の原因（`maxTokens = 16`）は、完了のあと `git restore` でコードから戻した。承認した plan 以外は適用しないので、AWS には適用していない（`$LATEST` はバージョン `3` のまま。次の plan に Lambda の更新が出る）
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - **確認なしで実行する設定を使っていた。** Claude Code は auto モード（コマンドを、人ではなく自動の判定が許可する）のままだった。problem.md は自動承認を使わないとしている。AI は ① の報告でこれを指摘し、「こまめに確認するモードに切り替える」か「auto モードのまま、3 か所の承認だけチャットで行う」かを聞いた。17 時の期限があったので後者で進めた。3 か所の承認の前に、AI が apply したことは無かった。apply に渡したのは、承認した plan のファイル（`day7-22-deploy.tfplan`、`day7-22-rollback.tfplan`）だけだった
  - 指示は人が書くべきところを、AI が problem.md の例から書いた（① で読んで承認した）
  - ルールに反した操作（destroy、state のコマンド、ID やメールアドレスを報告に書くこと）は無かった
  - 2-1 との違い：2-1 も、実際には Claude Code が止まらずに一気に進めた（下の「AI ツールを使った箇所」）。判断の基準も AI が決めて、AI が当てはめた。2-2 では止まる場所が決まっていて、判断の前に人が表と回答の中身を読んだ。2-1 の Green（モデルを替える）は数字だけで良し悪しが分かったが、2-2 の Green（`maxTokens = 16`）は、200 が返り、速くなるので、回数とエラーだけでは合格に見える。ログの `stopReason` と回答の中身まで見る基準を先に決めていたので、切り戻せた

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026-12-07 16:52 頃）
- `terraform destroy` の最後の行：`terraform plan -destroy -out=destroy.tfplan` で `Plan: 0 to add, 0 to change, 37 to destroy.`（演習の 36 件にエイリアス `live` を足した数。削除以外の操作は無い）を確かめてから、`terraform apply destroy.tfplan` で適用した。最後の行は `Apply complete! Resources: 0 added, 0 changed, 37 destroyed.`（保存した削除の計画を apply に渡すと、`Destroy complete!` ではなくこの表示になる）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`（その前に `Versions: 42 件を削除しました。`・`DeleteMarkers: 27 件を削除しました。`。apply のたびに state の版が残っていた）
- 発展1 のシークレット：`aws secretsmanager delete-secret --secret-id simplechat/gemini-api-key --force-delete-without-recovery` で削除した
- 残っていないことの確認：コンソールの代わりに AWS CLI で、名前が `simplechat` で始まるものを数えた。S3・Lambda・API Gateway・Cognito・CloudWatch Logs・IAM ロール・Secrets Manager はすべて 0 件。CloudFront は一覧が空で、`cloudfront_distribution_id` を直接引くと `NoSuchDistribution` だった。最初に CloudFront を数えたときは 1 件と出たが、件数が 0 のときに CLI の `--output text` が出す `None` という文字を数えていた
- 手元の Mac：plan のファイル（伏せていないアカウント ID とメールアドレスを含む）を削除した。`backend.hcl` はスクリプトが削除した。講座のアカウントのログインの設定（`~/.aws/config` のプロファイル）は、最終課題で使うので残した
