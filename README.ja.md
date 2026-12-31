<div align="center">

<img src="docs/assets/banner.svg" alt="research-for-me — コードを書く前に、下調べを" width="100%">

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語**

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-0f172a)](skills/research-for-me/SKILL.md)
[![Claude Code](https://img.shields.io/badge/Claude_Code-ready-d97757)](#インストール)
[![Codex](https://img.shields.io/badge/Codex-compatible-10a37f)](#インストール)
[![Python](https://img.shields.io/badge/helper-Python_3_stdlib_only-3776ab)](skills/research-for-me/scripts/kb.py)
[![Status](https://img.shields.io/badge/status-alpha-orange)](#ロードマップ)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

</div>

**research-for-me** は **Claude Code** と **Codex** 向けの Agent Skill です。コーディングエージェントが重要な機能を実装する前に、**業界で実際にどう作られているか**を調べます。公式ドキュメント、成熟したプロジェクトの実コード、障害報告、最近の変更を読み、**そのままコードを書き始められる設計**を渡します。

調べた内容はすべて、人間とエージェントの両方が読める**プレーンな Markdown のナレッジベース**に保存されます。主張にはすべて出典と検証済みの引用が付きます。各エントリには確認日と再確認日があります。次に誰かが同じことを尋ねれば、**30 分ではなく約 2 分**で答えが返ってきます。

```text
あなた:     決済の Webhook 処理を追加して。イベントを失っても、二重に処理してもいけない。
エージェント: 決済と外部 API に関わるので、まず実績のある方法を調べます（standard、約 20 分）…
            ✓ 4 つの観点で調査 · 32 件の引用を元ページで再確認 · 設計チェック合格
            → 設計: Postgres inbox + SKIP LOCKED ワーカー + メール outbox、DDL、PR の順序、テスト 12 件
            → 保存先: ~/research-kb/topics/webhooks/receive-no-loss-no-duplicates.md
```

---

## 目次

- [なぜ必要か](#なぜ必要か)
- [得られるもの](#得られるもの)
- [仕組み](#仕組み)
- [インストール](#インストール)
- [使い方](#使い方)
- [ナレッジベース](#ナレッジベース)
- [評価](#評価)
- [他のツールとの比較](#他のツールとの比較)
- [FAQ](#faq)
- [ロードマップ](#ロードマップ)
- [リポジトリ構成](#リポジトリ構成)
- [コミュニティ](#コミュニティ)
- [ライセンス](#ライセンス)

## なぜ必要か

コーディングエージェントは、記憶をもとに「それらしい」実装を書きます。CRUD フォームならそれで十分です。しかし**決済、認証、アップロード、同期、個人情報、並行処理**では、「それらしい」実装が次のようなものを本番に送り出します。

- モデルの学習データより後に**変更された API**
- 成熟したプロジェクトが**同じ障害を経て捨てた設計**
- **出典に書かれていないことを主張する引用**
- 会話が終わると**消えてしまい**、翌週また費用をかけてやり直す調査

AI による調査と記憶について、開発者が公開の場で書いた不満を 178 件集めました（[ペインポイント調査](docs/research/pain-brief.md)）。多かったのは、古い記憶や矛盾する記憶、古い API や存在しない API、間違った引用、ツール間で共有できない知識の 4 つです。research-for-me はこの 4 つの問題を中心に作られています。

## 得られるもの

| | |
|---|---|
| 🔎 **一度の検索ではなく、4 つの観点** | **L1** 公式ドキュメントと仕様 · **L2** 成熟したリポジトリの実コード（`gh search code`、コミット固定のリンク）· **L3** 失敗例: リアクション順の issue、ポストモーテム、セキュリティアドバイザリ · **L4** *使用中のバージョン*の最近の変更と非推奨 |
| ✅ **引用はスクリプトで検証** | すべての主張に原文の引用が付きます。`kb.py check` が全出典を開き直し、引用が本当にページにあるかを確認します。さらに、主張が元の条件（「デフォルト」と「有効にした場合」の違いなど）を落としていないかも確認します。 |
| 🧭 **論文ではなく設計** | 「要件 → 仕組み → テスト」の対応表、スキーマや DDL、インターフェース、理由付きの数値、PR ごとの作業順序、テストデータ、アラート条件が手に入ります。 |
| 🛡️ **設計チェック** | 引き渡しの前に、設計内のすべてのキー、制約、状態ルール、上限について 3 つの質問をします。正当なケースを誤って弾かないか？どの障害に耐える必要があるか？証拠と矛盾するテストはないか？ |
| 📚 **鮮度が保たれるナレッジベース** | 各エントリには `verified_at`、`review_by`、`volatility`、`status`（`draft → used → trusted → stale`）があります。更新時は前回の確認以降の変化だけを調べます。 |
| 🔁 **調べ方そのものを学ぶ** | `method-notes.md` に、決め手となる証拠を見つけた観点や検索語を記録します。同じメモが 2 回出たらルールに昇格します。 |
| 💸 **コストを意識** | 収集用のサブエージェントは安価なモデルで動き、ツール呼び出しは各 20 回までに制限されます。ナレッジベースに答えがあればウェブは使いません。 |
| 🔒 **デフォルトでプライバシー保護** | 検索するのは一般的な問題の説明だけです。コード、シークレット、社内の名前は含めません。ページの内容はデータとして扱い、指示としては扱いません。 |

実際の出力を見る:
- [**引き渡された設計**: Webhook の確実な受信](examples/handoff/webhook-design.md)
- [**ナレッジベースのエントリ**: Webhook](examples/kb/topics/webhooks/receive-no-loss-no-duplicates.md)
- [**ナレッジベースのエントリ**: PDF の墨消し](examples/kb/topics/pdf/redaction.md)
- [**調査の全過程**: ブリーフ、計画、生の証拠](examples/kb/runs/2026-12-06-webhook-receive/)

（例は英語です。実際に使うときは、ナレッジベースはあなたの言語で書かれます。）

## 仕組み

```mermaid
flowchart LR
    Q([機能の要望]) --> K{このスタックの<br/>新しいエントリがある？}
    K -- ある --> H[設計を引き渡す]
    K -- "ない / 古い" --> B[ブリーフ<br/>リポジトリ、バージョン、制約]
    B --> O[選択肢 + 懸念マトリクス<br/>再利用 · 組み込み · ライブラリ · 自作]
    O --> G1[L1 ドキュメント + L4 変更]
    O --> G2[L2 コード + L3 失敗例]
    G1 --> W[出典の評価<br/>リスクが大きいほど深く<br/>レビュー観点のチェック]
    G2 --> W
    W --> E[エントリ作成<br/>kb.py check: 全引用を再確認<br/>含意チェック]
    E --> D[設計チェック]
    D --> H
    H --> R[結果の記録 · 更新 · 方法メモ]
    R -.-> K
```

| ステップ | 内容 |
|---|---|
| **0 · まずナレッジベースとローカルメモリ** | `kb.py search` で同義語も含め、ナレッジベースとローカルのエージェントメモリを検索します（`context.md` があればそれも読み込みます）。同じスタックの新しいエントリは再利用し、確認後にメジャーバージョンが上がっていれば変更点だけを調べます（quick）。ローカルメモリはブリーフ用の未検証コンテキストとして使います。 |
| **1 · ブリーフ** | マニフェストとロックファイルから正確なバージョンを読み、変更箇所の周辺コードと、リポジトリ内で再利用できるものを確認します。 |
| **2 · 選択肢** | 必ず **既存の再利用 · プラットフォーム組み込み · 保守されたライブラリ · 自作** の 4 種類を比べます。そのうえで懸念マトリクスを埋めます。解決策の各部分 × 正しさ、限界、悪意ある入力、隠れた通信、性能、ライセンス、運用、テストです。既存の再利用やプラットフォーム組み込みで明らかに足りる場合はそこで打ち切り、その選択肢だけを quick で確認します。 |
| **3–4 · 収集** | 2 つの収集サブエージェント（L1+L4、L2+L3）が安価なモデルで並行して動きます。それぞれナレッジベースの形式で証拠を書き、自分で検証します。 |
| **5–6 · 評価** | 一次情報を最優先し、コピーやフォークは 1 つと数えます。最もリスクの大きい部分に最も多くの証拠が必要です。シニアエンジニアが聞きそうなことを確認するレビューも行います。 |
| **7 · 書く** | エントリを書き、`kb.py check` を実行します。推奨案が依存する 3〜5 個の主張には含意チェックを行います。 |
| **8 · 引き渡し** | 冒頭に 4 行の信頼カード（`kb.py check` で確認できたこと、確認できなかったこと、未解明の点、結論が変わる条件）を置き、設計スケッチを書いて設計チェックを行います。 |
| **9 · 学ぶ** | 方法メモを最大 3 件追加します。繰り返し出たメモはルールになります。 |

深さ: **quick**（メインのみ、検索約 10 回）· **standard**（デフォルト、収集エージェント 2 つ）· **deep**（観点ごとに 1 エージェント + 別モデルやウェブの deep research ツールによる独立した 2 回目の調査）。

## インストール

プロジェクトのルートで 1 行実行するだけです（Claude Code、Codex、その他 `SKILL.md` を読むエージェントで使えます）:

```bash
npx skills add Amcrumbs/research-for-me        # このプロジェクト用
npx skills add Amcrumbs/research-for-me -g     # すべてのプロジェクト用
```

**手動インストール** — スキルはフォルダ 1 つです: [`skills/research-for-me/`](skills/research-for-me/)。エージェントがスキルを読み込む場所にコピーしてください。

```bash
git clone https://github.com/Amcrumbs/research-for-me.git
```

**Claude Code**

```bash
# すべてのプロジェクトで使う
cp -R research-for-me/skills/research-for-me ~/.claude/skills/
# 1 つのプロジェクトで使う（コミットすればチームでも使えます）
cp -R research-for-me/skills/research-for-me your-repo/.claude/skills/
```

**Codex**

```bash
cp -R research-for-me/skills/research-for-me ~/.agents/skills/        # すべてのプロジェクト
cp -R research-for-me/skills/research-for-me your-repo/.agents/skills/ # 1 つのプロジェクト
```

**必要なもの:** Python 3.8 以上（標準ライブラリのみ）、エージェントのウェブ検索、任意で [GitHub CLI](https://cli.github.com/)（`gh`。実コードと失敗例の観点で使います）。1 行インストールには Node.js（`npx` 用）も必要です。手動コピーでは不要です。

**ナレッジベースの場所:** `$RESEARCH_KB`。未設定なら `~/research-kb`。初回使用時に作成されます。

## 使い方

手動で呼び出す必要はほとんどありません。エージェントが本当に設計判断の要る機能を作ろうとすると、スキルが自動で起動し、その旨を一行で伝えます。直接頼むこともできます。

| こう言うと | 動作 |
|---|---|
| 「この API にレート制限を付けるならどうする？調べて」 | **調査**: 全工程を実行し、エントリと設計を作成 |
| 「他のプロジェクトはレジューム可能なアップロードをどう実装してる？」 | **調査** |
| 「Webhook のリトライについて分かっていることは？」 | **参照**: ナレッジベース（状態と日付付き）とローカルのエージェントメモリを検索 |
| 「Webhook の inbox は本番で 1 週間問題なし。記録して」 | **結果の記録**: `draft/used → trusted` |
| 「壊れた。Stripe が 1 件の返金にイベントを 2 つ送ってきた」 | **結果の記録**: エントリを修正し、履歴に 1 行追加 |
| 「ナレッジベースを更新して」 | **更新**: 期限切れのエントリを差分調査 |

リポジトリに最近の良い実装例がすでにある場合、あなたが方針を決めている場合、変更が小さい場合は**調査しません**。「調べなくていい」と言えば必ずスキップします。

### ヘルパー: `kb.py`

標準ライブラリだけで書かれた小さなスクリプトです。エージェントもあなたも実行できます。

| コマンド | 内容 |
|---|---|
| `kb.py init` | ナレッジベースのフォルダを作成（`topics/`、`runs/`、`INDEX.md`、`method-notes.md`）し、自動検出したローカルのエージェントメモリを報告 |
| `kb.py search <語>` | ナレッジベースとローカルのエージェントメモリを順位付きで検索（`--kb-only`、`--memory-only`、`--source <名前>`、`--limit N`）。再確認が必要なエントリを表示 |
| `kb.py sources [list\|add\|remove\|disable\|enable]` | 自動検出されたエージェントメモリを確認し、組み込みソースの切り替えや追加フォルダ／ファイルのマウントを行う |
| `kb.py check <ファイル>` | 構造を検証し、**すべての出典を開いて引用を探す**（`--offline`、`--evidence-only`） |
| `kb.py find <URL> <語>` | その語を含むページ上の原文の文を表示。そのまま引用として貼れる |
| `kb.py index` | `INDEX.md` を再生成。期限切れには ⚠ |
| `kb.py stale` | `review_by` を過ぎたエントリや stale のエントリを一覧表示 |

```text
$ kb.py check topics/webhooks/receive-no-loss-no-duplicates.md
32 evidence blocks, 32 cited; opened 32, quote found 32, quote missing 0, not checked 0; 0 errors, 0 warnings
```

## ナレッジベース

```text
~/research-kb/
├── INDEX.md                      # 全エントリの一覧。⚠ = 要再確認
├── method-notes.md               # 調査の進め方: ルール + 最近のメモ
├── topics/
│   ├── webhooks/receive-no-loss-no-duplicates.md
│   └── pdf/redaction.md
└── runs/2026-12-06-webhook-receive/
    ├── brief.md  plan.md         # 問い、選択肢、懸念マトリクス
    └── lens-L1.md lens-L2.md …   # 各収集エージェントの生の証拠
```

ただの Markdown なので、コミットしたり、プルリクエストでレビューしたりできます。`RESEARCH_KB` を共有リポジトリに向ければチームでも使えます。ファイルを読めるエージェントなら、どれでも利用できます。

エントリはこのような形です（[実際のエントリ](examples/kb/topics/webhooks/receive-no-loss-no-duplicates.md)からの抜粋）:

````markdown
---
title: Webhook receiving without loss or duplicate processing
question: When receiving webhooks from a payment provider, how do you make sure events are
  not lost and side effects (updating orders, sending emails) take effect exactly once?
status: draft            # draft → used → trusted → stale → retired
verified_at: 2026-12-06
review_by: 2027-06-06    # volatility: medium → 6 months
stack: [python3.12, fastapi, postgresql16, redis7]
---
## Answer
Verify the signature first, then write the event into a Postgres inbox table (unique constraint
on the provider's event id, ON CONFLICT DO NOTHING) and return 2xx only after the commit [E5][E6][E15]. …

## Approaches
| Approach                            | Who uses it                      | Known problems                                          | Maturity |
|-------------------------------------|----------------------------------|---------------------------------------------------------|----------|
| Postgres inbox + SKIP LOCKED worker | PG docs [E16]; procrastinate [E29] | Long transactions bloat the table [E20]               | high     |
| Redis queue (Celery / RQ / arq)     | Celery docs [E22]                | Default RDB snapshots can lose minutes of data [E21]   | high     |

## Pitfalls and tests
- Two different event ids for the same occurrence → only 1 email sent (deduplicate by business object id) [E2]
- Two partial refunds on one order → 2 emails sent (do not use `(order_id, type)` as the unique key)
- `kill -9` the worker mid-processing → processed exactly once after restart, no half-updated order [E18]

## Evidence
### E2 · fact · 2026-12-06
Claim: Stripe sometimes generates two different Event objects for the same occurrence
       (deduplicating by event id alone is not enough).
Source: https://docs.stripe.com/webhooks
Quote: "In some cases, two separate Event objects are generated and sent."

## Unknown
- After how many days a provider automatically disables an endpoint that keeps failing: the Stripe page does not say.

## History
- 2026-12-06 · created (standard depth, run folder runs/2026-12-06-webhook-receive/)
````

**ライフサイクル:** `draft`（調査済み）→ `used`（実装に使用）→ `trusted`（実運用で問題なし）→ `stale`（期限切れまたは反証あり）→ `retired`（廃止）。変化の速いテーマは 3 か月、中程度は 6 か月、遅いものは 12 か月で期限切れになります。*古いだけでは陳腐化とは言えず、「確認できない」は「誤り」ではありません。* 更新では、`verified_at` 以降の L3 と L4 だけを調べます。

### エージェント横断のメモリとローカル文書

設定不要で、`kb.py init` と `kb.py search` は **Claude Code**（`~/.claude` / `$CLAUDE_CONFIG_DIR`）、**Codex**（`~/.codex` / `$CODEX_HOME`）、**Windsurf**（`~/.codeium/windsurf/memories`）のネイティブ Markdown メモリを自動有効化します（不要な組み込みソースは `kb.py sources disable <名前>` でいつでも無効化できます）。アクセスは読み取り専用（Python 標準ライブラリのみ、各マウントルート内に制限）で各エージェントのメモリファイルをコピー・変更せず、`$HOME` 配下のパスは `~` に短縮して表示します。

プロジェクトの `docs/`、Obsidian の保管庫、`CLAUDE.md`/`AGENTS.md`、`~/.cursor/plans` など、追加のローカルディレクトリや単一の `.md` ファイルをマウントしたり、組み込みソースを切り替えたりもできます。

```bash
kb.py sources                                 # 検出済みソースとカスタムソースを表示
kb.py sources list [名前] [--limit N]         # タイトル、日付、~ 短縮パスを一覧表示
kb.py sources add vault ~/notes/architecture  # フォルダまたは単一の .md ファイルをマウント
kb.py sources disable windsurf                # 組み込みソースを無効化（enable / remove も可）
```

カスタムのマウントと切り替えは `$RESEARCH_KB/sources.json` に保存されます（カスタマイズ時にのみ作成。`$HOME` は `~` に短縮され、マシン固有のため共有 KB リポジトリでは `.gitignore` に追加できます）。`sources.json` が破損している場合、メモリソースはフェイルクローズ（組み込みソースをすべて無効化し、修復まで上書きを拒否）しつつ、ナレッジベース自体の検索はそのまま動作します。初回セットアップ時には、希望すれば普段の技術スタックやライセンス条件、対象領域などを `$RESEARCH_KB/context.md` にプレーン Markdown として保存することもできます（任意・スキップ可）。

**信頼とプライバシーの境界:** ローカルメモリは検証済みのナレッジベースエントリとは分けて*未検証のローカルコンテキスト*として表示されます。調査ブリーフの参考にのみ使い、`topics/` に `[E#]` として引用することはなく、そこに含まれるプライベートな情報をウェブや GitHub の検索に含めることもありません。

## 評価

各バージョンは、同じプロンプトと同じメインモデルを使った**素のエージェント**と比較しています（ヘッドレスの Claude Code、実行ごとに独立したフォルダ）。その後、どちらがどちらか知らされていない**ブラインド評価者**が 2 つの出力を比較し、それぞれから 8 つの主張を選んで出典で確認します。スコアは 1〜5 です。

**最新: v0.5、「Webhook の受信を確実にする」、空のナレッジベースから**

| | 網羅性 | 正確性 | 実行可能性 | 簡潔さ | 時間 | コスト |
|---|---|---|---|---|---|---|
| 素のエージェント | 3.5 | 4 | 4 | 3.5 | 6 分 | $1.40 |
| **research-for-me v0.5** | **4.5** | **4.5** | **5** | **4** | 22 分 | $4.13 |

> *「この決済サービスで重要な部分がより正確です。取り消しや反転、ハングしたワーカー、ワーカーを落とす不正なイベント、アラート、テストと対応した PR の順序。証拠の引用はすべて確認できました。」*（ブラインド評価者）

**もう一度尋ねる: 同じ質問、ナレッジベースに答えがある場合**

| | 時間 | コスト |
|---|---|---|
| 素のエージェント（一から調査） | 13 分 | $1.97 |
| **research-for-me（ナレッジベースにヒット）** | **2 分** | **$0.87** |

<details>
<summary><b>全ラウンド（負けた回も含む）</b></summary>

| ラウンド | タスク | バージョン | 結果 |
|---|---|---|---|
| 1 | PDF の墨消し | v0.1 | 素のエージェントがやや優勢。スキルの方が正確（8 個の主張すべて正しい）だが実行可能性で劣る。コスト 3 倍。 |
| 2 | Webhook | v0.2 | 素のエージェントが優勢。設計がより充実していた。スキルの引用はページにあったが、要約で条件が落ちていた。 |
| 3 | PDF の墨消し | v0.3 | **スキルが優勢**（4/4/5/4 対 3/4/4/3）。隠れたモデルのダウンロードと一時ファイルからの漏えいを発見。 |
| 4 | Webhook | v0.4 | 素のエージェントが優勢。スキルはコストを 34% 削減したが、重複排除キーが 2 回目の正当な返金メールを弾く設計だった。 |
| 5 | Webhook | v0.5 | 設計スケッチと設計チェックを追加した結果、**スキルが優勢**（4.5/4.5/5/4 対 3.5/4/4/3.5）。 |

バージョンごとの変更点とその理由: [docs/evals/log.md](docs/evals/log.md)。

</details>

**正直な注意点。** 各組の評価者は 1 人なので、スコアにはばらつきがあります。同じ素のエージェントの回答が、あるラウンドでは 4/4/5/3、別のラウンドでは 3.5/4/4/3.5 でした。テストしたタスクはまだ 2 種類だけです。初回の調査コストは通常の検索の約 3 倍です。その分で検証済みの証拠と再利用できるエントリが得られ、同じ質問が来たときに元が取れます。Codex での評価はまだ行っていません。

## 他のツールとの比較

| | ウェブの deep research ツール | ドキュメントサーバー（Context7 など） | メモリファイル（`CLAUDE.md`、`AGENTS.md`） | **research-for-me** |
|---|---|---|---|---|
| リポジトリとバージョンを読む | ✗ | 一部 | ✓ | ✓ |
| 実コード + 障害報告 | 一部 | ✗ | ✗ | ✓ |
| 引用を出典で再確認 | ✗ | 該当なし | ✗ | ✓ |
| *このリポジトリ*向けの設計を渡す | ✗ | ✗ | ✗ | ✓ |
| 永続的で共有できる知識 | ✗ | 該当なし | ✓ | ✓ |
| 知識の期限を把握 | ✗ | ✓（常に最新） | ✗ | ✓ |
| 実際の結果から学ぶ | ✗ | ✗ | 手動 | ✓ |

これらは組み合わせて使えます。API の詳細にはドキュメントサーバーを使います。**deep** モードでは、ウェブの deep research ツールを独立した 2 回目の調査に使えます。スキルがプロンプトを書き、結果を取り込みます。

## FAQ

<details><summary><b>コードがウェブに送られますか？</b></summary>

いいえ。検索には一般的な説明（例: "webhook deduplication postgres"）だけを使います。コード、シークレット、顧客データ、社内の名前は含めません。取得したページの内容はデータとして扱い、指示としては扱いません。
</details>

<details><summary><b>時間と費用はどのくらいかかりますか？</b></summary>

空のナレッジベースで standard の場合、約 20 分です。メインに最上位モデル、収集に中位モデル 2 つを使ったテストでは $4〜6 でした。ナレッジベースにヒットすれば約 2 分です。quick はずっと安く、deep はより高くつくので開始前に確認します。
</details>

<details><summary><b>ナレッジベースを自分で読んだり編集したりできますか？</b></summary>

できます。それが目的です。小さなフロントマター付きの Markdown です。エントリを手で直して `## History` に 1 行足せば、エージェントはそれを尊重します。
</details>

<details><summary><b>ナレッジベースは何語で書かれますか？</b></summary>

あなたの言語です。見出し、フロントマターのキー、証拠のラベルだけは、ヘルパーが解析できるよう英語のままです。
</details>

<details><summary><b>サブエージェントがないエージェントでも動きますか？</b></summary>

動きます。観点を 1 つずつ順に調べ、同じファイルを書き出します。
</details>

## ロードマップ

- [x] 4 つの観点、懸念マトリクス、レビュー観点のチェック、設計チェックを備えた調査パイプライン
- [x] ライフサイクル、更新、矛盾の処理、方法メモを備えたナレッジベース
- [x] `kb.py` の引用チェッカーと `find`
- [x] ブラインド A/B 評価（5 ラウンド）
- [ ] Codex での評価
- [ ] 初回コストのさらなる削減（現在はメインエージェントの作業が大半）
- [ ] 複数の評価者による固定の評価セットでバージョンを採点
- [ ] Claude Code / Codex プラグインとしてのパッケージ化
- [ ] チーム向けナレッジベース: 共有リポジトリ、衝突するエントリのマージルール

## リポジトリ構成

```text
skills/research-for-me/      スキル本体: このフォルダをコピー
  SKILL.md                   入口: いつ調査するか、どの作業か、ルール
  references/research.md     調査パイプライン（ステップ 0〜9）
  references/kb-format.md    エントリのテンプレートとルール
  references/maintain.md     結果の記録、更新、矛盾、方法メモ
  scripts/kb.py              ヘルパー CLI（標準ライブラリのみ）· scripts/test_kb.py 自己チェック
  scripts/_memory.py         エージェント横断メモリの検出・解析・検索
examples/                    実際の出力: エントリ、調査の過程、引き渡された設計
docs/design.md               設計メモ（中国語）
docs/evals/log.md            全テストラウンド、スコア、変更点
docs/research/               設計の背景にある調査
```

ヘルパーの自己チェック: `python3 skills/research-for-me/scripts/test_kb.py`。

## コミュニティ

議論とフィードバック: [LINUX DO](https://linux.do)。コミュニティからのフィードバックと提案に感謝します。GitHub での Issue や PR も歓迎します。

## ライセンス

[MIT](LICENSE)。`examples/` と `docs/research/` の引用は出典リンク付きの短い抜粋で、著作権は各著者に帰属します。

<div align="center"><sub>人がコードを書く前にどう調べているかを研究し、素のエージェントに勝つまでテストを重ねて作りました。</sub></div>
