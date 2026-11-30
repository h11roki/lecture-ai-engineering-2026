# 第6回 解答

## 演習

モデルは gemini-3.5-flash-lite。

- STEP 1 のツールの名前：`glossary_search_glossary`（第5回までのエージェント `app.agent` のツールは `search_materials`、`make_quiz`、`save_learning_log` の 3 つ）
- STEP 2 の [tool call]：`glossary_search_glossary({'query': '3レベル'})`
- STEP 3 の [tool call]：`fetch_fetch({'url': 'https://modelcontextprotocol.io/'})`
- STEP 4 の [tool call]：
  - `aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Amazon S3 バージョニング'})`
  - `aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Using versioning in S3 buckets'})`
- 気づき・疑問：
  - STEP 2 は用語集どおりに答えた（入力 709 tokens、モデル応答 2 回）
  - STEP 3 で、fetch サーバーはページを取る前に `robots.txt` を確かめていた。`https://modelcontextprotocol.io/` は 307 でリダイレクトされ、リダイレクト先でもう一度 `robots.txt` を確かめてから本文を取った
  - STEP 4 で増えたツールは 5 個（`read_documentation`、`search_documentation`、`list_regions`、`get_regional_availability`、`retrieve_skill`）。名前が `aws_aws___…` になるのは、サーバー側のツール名がもともと `aws___` で始まり、その前に設定のサーバー名 `aws_` が付くため
  - STEP 4 の 1 回目は日本語の検索語で、関係の薄い記事（S3 の InternalError）が 1 位だった。モデルは英語の検索語で引き直してから答えた
  - サーバーを足すほど、どの質問にもツールの説明文が付いて送られる。STEP 2 と同じ流れ（ツール 1 回、モデル応答 2 回）の質問が、fetch と aws を足した後は入力 5,000 tokens 台になった（宿題の基礎の「第2回では何を学びますか？」で 5,481〜5,932 tokens）

## 宿題

- 取り組んだレベル：基礎・実装・発展の 3 つ
- やったこと・結果・気づき：レベルごとに下に書く

### 基礎：get_lecture_summary も公開する

- やったこと：`app/mcp_server.py` の `TODO` の行を、`server.tool()(tools.get_lecture_summary)` に置き換えた（済んだ TODO は消した）。`git status` で変わったのは `app/mcp_server.py` だけで、エージェント側（`app/mcp_agent.py`、`app/mcp_servers.json`）は変えていない
- 結果：
  - `--list-tools` に `glossary_get_lecture_summary` が増えた
  - 「第2回では何を学びますか？」で `glossary_get_lecture_summary({'lecture': 2})` が呼ばれ、要点（`data/lectures/02.md`）のとおり、事前学習とファインチューニングの違い、SFT、PEFT と LoRA、Colab での演習を答えた
  - 公開する前に同じ質問をすると、`glossary_search_glossary({'query': '第2回'})` で第2回の用語（LoRA、PEFT、QLoRA）を引き、そこから答えを組み立てていた。SFT や事前学習との違いは抜けていた
  - `uv run pytest -q` はすべて通った
- 気づき：エージェントは起動するたびにツールの一覧をサーバーに問い合わせるので、サーバーを変えるだけでモデルの行動が変わる。逆にいえば、外部のサーバーの作者がツールを足したり説明文を変えたりすると、使う側が知らないうちに行動が変わる。演習で fetch サーバーの版を固定したのは、このためだと思う

### 実装：make_quiz を公開し、範囲外の回を分かりやすく伝える

- やったこと：
  1. 第3回の `make_quiz` を `server.tool()(tools.make_quiz)` で公開した
  2. そのまま「第99回のクイズを作って」と聞くと、2 回とも `make_quiz` を呼ばずに「第99回は存在しない」「第1回〜第N回の範囲で」と答えた。2 回目は「用語集やカリキュラムを確認したところ」と書いていたが、何も確認していない。範囲外のメッセージをどれだけ分かりやすくしても、呼ばれなければモデルに届かない
  3. `make_quiz` の説明文（docstring）に「講座に無い回や、用語がまだ無い回を指定されたときも呼ぶ。問題を作れる回を返す」を足した。説明文はそのままモデルに渡るので、エージェント側を変えずに呼ばれ方を変えられる
  4. 範囲外のメッセージを 2 つに分けた。講座に無い回（第1〜13回の外）は「第99回はありません。この講座は第1回から第13回までです。確認問題を作れるのは第1・2・3・4・6回です。」、講座にあるが用語がまだ無い回は「第5回の用語は、まだ用語集にありません。確認問題を作れるのは第1・2・3・4・6回です。」。講座の回数はデータに無いので、`app/tools.py` に `LECTURE_COUNT = 13` として置いた
  5. テストを足した（API キー不要）。偽の用語集で、範囲の外側（第0回、第14回）と内側（第2回、第13回）の境目のメッセージを確かめる。MCP 経由で範囲のメッセージがモデルに戻ること、サーバーが 3 つのツールを公開していることも確かめる
  6. 比べるために、範囲外を `raise` にした版も一時的に試した（コミットしていない）
  7. PR のレビューで、基礎で公開した `get_lecture_summary` も、第99回に「要点はまだありません。用意されている回: 01, 02, …」と返していると指摘された。第99回がいずれ来るように読めるので、`make_quiz` と同じく「この講座は第1回から第13回まで」「要点があるのは第1・2・3・4・6回」と伝えるように直した。「第99回では何を学びますか？」で `glossary_get_lecture_summary({'lecture': 99})` が呼ばれ、モデルは範囲を伝えた
- 結果（「第99回のクイズを作って」）：

| 条件 | ツールの呼び出し | モデルに届いた内容 | 回答 |
|---|---|---|---|
| 直す前（元の説明文とメッセージ） | 呼ばれない（2 回とも） | なし | 「第99回は存在しない」「第1回〜第N回」と範囲をぼかした |
| 直した後（`return`） | `glossary_make_quiz({'lecture': 99})`（2 回とも） | `[tool return]` 第99回はありません。この講座は第1回から第13回までです。確認問題を作れるのは第1・2・3・4・6回です。 | 範囲と作れる回をそのまま伝えた |
| 直した後、第5回（用語がまだ無い） | `glossary_make_quiz({'lecture': 5})` | `[tool return]` 第5回の用語は、まだ用語集にありません。… | 「まだ作成されていません」と、講座に無い回とは違う言い方で伝えた |
| `raise ValueError`（試しただけ） | `glossary_make_quiz({'lecture': 99})` | `[tool error]` Error executing tool make_quiz | 範囲も作れる回も分からず、「他の回（例えば、気になるトピックのある回など）」とあいまいに案内した |
| `raise ToolError`（試しただけ） | `glossary_make_quiz({'lecture': 99})` | `[tool error]` Error executing tool make_quiz: 第99回はありません。… | 範囲と作れる回を伝えた |

- 気づき・疑問：
  - MCP の Python SDK は、ツールが `ToolError` を出したときだけ、その文を「Error executing tool make_quiz: …」の形でモデルに渡す。ほかの例外（`ValueError` など）は「落ちた」とみなし、文はサーバーのログ（標準エラーのトレースバック）にだけ残して、モデルには決まった文しか渡さない。内部の情報を外に出さないための作りだと思う
  - Pydantic AI は `[tool error]` を「呼び直してよい」という合図としてモデルに渡す。毎回ツールを呼ぶ偽モデルで試すと、呼び直しの上限（1 回）を超えてエラーで止まった。範囲外の回は呼び直しても直らないので、`return` で普通の結果として返すほうが合っている
  - `make_quiz` は `app/agent.py` からも直接使うので、MCP の SDK の `ToolError` には依存させず、`return` にした
  - 説明文に 1 文足しただけで、呼ばれなかったツールが 2 回とも呼ばれた。サーバーの作者が書く説明文が、モデルの行動を決めている

### 発展：Claude Code の MCP サーバーの設定方法を調べる

- 選んだソフトウェア：Claude Code（普段の開発に使っている）
- 調べた日：2026-11-30
- 参照した公式ドキュメント：https://code.claude.com/docs/en/mcp
- 調べたのは公式ドキュメントだけで、Claude Code の設定は実際には変えていない

| 調べること | Claude Code | 演習の `app/mcp_servers.json` |
|---|---|---|
| 設定を書く場所 | コマンド `claude mcp add` で登録する。中身は、local と user のスコープは `~/.claude.json`、project のスコープはプロジェクトのルートの `.mcp.json` に入る | このリポジトリの `app/mcp_servers.json`（`app/mcp_agent.py` が読む場所） |
| コマンドで起動する書き方 | `claude mcp add [options] <name> -- <command> [args...]`。`--` の後ろが、そのままサーバーを起動するコマンドになる。JSON では `"command"`、`"args"`、`"env"`。`type` が無い項目は stdio として読む | `"command"`、`"args"`（`"env"` も読む）。同じ形 |
| URL で接続する書き方 | `claude mcp add --transport http <name> <url>`。JSON では `"type": "http"` と `"url"`（`"headers"` で認証のヘッダーも渡せる）。**`type` の無い `url` の項目は設定の誤りとして読み飛ばされる**。SSE は非推奨 | `{"url": "..."}` だけで、`type` は書かない（コードが `url` の有無で見分ける） |
| 有効になる範囲 | local（既定）：このプロジェクトで自分だけ。project：このプロジェクトで、バージョン管理を通じてチームと共有。user：自分のすべてのプロジェクト。同じ名前が複数にあると local → project → user の順に優先し、項目は混ぜずに丸ごと使う | このリポジトリのエージェント（`app.mcp_agent`）だけ。リポジトリに入っているので、fork した人とも共有される |

- ほかの違い：
  - 環境変数の展開：Claude Code の `.mcp.json` では、`command`、`args`、`env`、`url`、`headers` の中で `${VAR}` と `${VAR:-default}` が使える。API キーなどを設定ファイルに直接書かずに済む。演習の設定ファイルは展開しない
  - 承認：Claude Code は、project スコープ（`.mcp.json`）のサーバーを使う前に、対話のセッションでは承認を求める（`claude -p` などでは聞けないので、聞かずに読み込む）。演習のエージェントは、設定に書かれたサーバーを聞かずに起動する
  - 安全の注意：公式ドキュメントにも「つなぐ前に、そのサーバーを信頼できるか確かめる」「外部の内容を取ってくるサーバーは、プロンプトインジェクションの危険につながる」とある。演習の補足（fetch の README の注意書き）と同じ考え方
- 演習の設定を Claude Code の `.mcp.json` に写すなら、`glossary` と `fetch` はそのまま読めて、`aws` だけ `"type": "http"` を足す必要がある（ドキュメントからの推測で、動かしてはいない）

```json
{
  "mcpServers": {
    "glossary": {"command": "uv", "args": ["run", "python", "-m", "app.mcp_server"]},
    "fetch": {"command": "uvx", "args": ["mcp-server-fetch==2026.11.11", "--no-readability-js"]},
    "aws": {"type": "http", "url": "https://knowledge-mcp.global.api.aws"}
  }
}
```

- 気づき：
  - どちらも `"mcpServers"` という同じ形なので、演習の設定ファイルはほぼそのまま読める。違いは、URL の書き方（`type`）と、範囲（スコープ）・承認・環境変数の展開という「共有と安全」のための仕組みが Claude Code にあること
  - 演習の設定ファイルはリポジトリに入っているので、Claude Code の project スコープに近い。ただ、Claude Code が project のサーバーを使う前に承認を求めるのに対して、演習のエージェントは聞かずに起動する。fork した人が知らないサーバーを足しても、気づかずに起動してしまう
