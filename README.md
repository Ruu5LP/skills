# skills

個人用の Codex・Claude Code 対応スキルです。

## インストール

### Codex（自動更新付き）

Linux・macOS が対象です。Python 3.10 以上、Node.js 22.20 以上、Git、認証済みの GitHub CLI（`gh`）が必要です。Git からも `Ruu5LP/skills` にアクセスできることを確認してください。

```bash
gh api repos/Ruu5LP/skills/contents/scripts/setup-codex-skills.py \
  -H 'Accept: application/vnd.github.raw+json' > setup-codex-skills.py &&
python3 setup-codex-skills.py
```

セットアップは全スキルをインストールし、Codex に更新フックを登録します。初回だけ Codex CLI の `/hooks` でフックを確認し、信頼してください。

以降は、新規セッションの起動時に、前回の確認から24時間以上経っていれば GitHub の `main` を確認します。更新対象は `Ruu5LP/skills` からインストール済みのスキルです。接続や更新に失敗しても、手元にある版で Codex の起動を続けます。新しいスキルの追加や更新フック自体の更新を取り込むには、上のセットアップを再実行してください。

### Claude Code（手動更新）

```bash
npx skills add Ruu5LP/skills --global --agent claude-code --skill '*'
```

インストール済みのスキルを個別に更新するには、`npx skills update --global commenting-pull-request-files` のように名前を指定します。

## スキルを開発するとき

編集するときはこのリポジトリを clone し、`<skill-name>/SKILL.md` と関連ファイルを修正します。下記の検証を実行し、スキルを追加・削除した場合は README の一覧も更新します。

## Skill の検証

Python 3.11 以上、Git、Bash が必要です。Python の仮想環境を有効にして、リポジトリのルートで実行します。

```bash
python -m pip install -r scripts/requirements-skills.txt
python scripts/check-skills.py
```

各 Skill を `skills-ref` で検証し、Skill 内の相対 Markdown リンクと Bash スクリプトの改行・構文も確認します。GitHub Actions では PR と `main` への push 時に同じチェックを実行します。

## Skill一覧

### 要件整理・計画

| スキル | できること |
| --- | --- |
| [`interview-me`](interview-me/SKILL.md) | 要望が曖昧なときに、目的や判断が必要な点を一問ずつ確認する |
| [`spec-driven-development`](spec-driven-development/SKILL.md) | 実装前に要件、変更範囲、受け入れ条件を仕様にまとめる |
| [`planning-and-task-breakdown`](planning-and-task-breakdown/SKILL.md) | 仕様を依存関係と確認方法が明確な実装タスクに分ける |
| [`setting-up-project-checks`](setting-up-project-checks/SKILL.md) | 新規開発の着手時に公式資料を引き、採用スタックの規約・静的検査・テストを整える |
| [`prioritization-advisor`](prioritization-advisor/SKILL.md) | チームやプロダクトの状況に合う優先順位付けの手法を選ぶ |
| [`impediment-prioritization`](impediment-prioritization/SKILL.md) | 障害や改善策を価値、コスト、導入しやすさ、リスクから採点する |

### 設計・実装・レビュー

| スキル | できること |
| --- | --- |
| [`codebase-design`](codebase-design/SKILL.md) | モジュールの境界やインターフェースを共通の設計語彙で検討する |
| [`mino-code-design`](mino-code-design/SKILL.md) | クラスや関数の命名、責務、分岐、抽象化を見直す |
| [`improve-codebase-architecture`](improve-codebase-architecture/SKILL.md) | コードベースの構造を調べ、改善候補を HTML レポートにまとめる |
| [`using-git-worktrees`](using-git-worktrees/SKILL.md) | Git worktree を使って変更を分離できる作業環境を用意する |
| [`dispatching-parallel-agents`](dispatching-parallel-agents/SKILL.md) | 独立した作業を分担し、並行して進めた結果をまとめる |
| [`subagent-driven-development`](subagent-driven-development/SKILL.md) | タスクごとにサブエージェントへ実装とレビューを割り当て、進捗を記録する |
| [`requesting-code-review`](requesting-code-review/SKILL.md) | レビュー対象の変更範囲と要件を明確にしてコードをレビューする |

### GitHub での作業

| スキル | できること |
| --- | --- |
| [`github-to-tickets`](github-to-tickets/SKILL.md) | 計画を依存関係付きの GitHub Issue に分ける |
| [`github-triage`](github-triage/SKILL.md) | GitHub Issue や PR の状況を調べ、ラベルや次の対応を決める |
| [`git-branch-pr`](git-branch-pr/SKILL.md) | Issue の確認から作業ブランチ、PR、チェック、マージまでを進める |
| [`commenting-pull-request-files`](commenting-pull-request-files/SKILL.md) | PR の Files changed で対象ファイル全体に1件ずつコメントする |

### リリース・振り返り

| スキル | できること |
| --- | --- |
| [`shipping-and-launch`](shipping-and-launch/SKILL.md) | 本番リリースのテスト、監視、段階展開、ロールバックを計画する |
| [`incident-postmortem`](incident-postmortem/SKILL.md) | 障害の影響、時系列、原因、再発防止策を整理する |
| [`reviewing-meetings`](reviewing-meetings/SKILL.md) | 文字起こしから会議の進行と本人の発言を振り返る |

`github-triage` / `github-to-tickets` / `codebase-design` / `improve-codebase-architecture` は [mattpocock/skills](https://github.com/mattpocock/skills)（MIT License）の該当skillから取り込んだもの（一部は自己完結するよう書き直し）。
`mino-code-design` はミノ駆動氏の公開資料に基づくこのリポジトリ独自のskill。ライセンス表記・出典は [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 参照。

`mino-code-design`（命名・関数/クラスレベル）と `codebase-design` + `improve-codebase-architecture`（モジュール/インターフェースレベル）はミクロ⇔マクロで補完関係にある。

PM運用の標準ルール、Issueの項目、受入条件、リスク・リリース・振り返りのテンプレートは [AGENTS.md](AGENTS.md) と [docs/pm-workflow.md](docs/pm-workflow.md) にまとめている。外部待ち・社内判断待ち・仕様待ちを区別し、受入条件が確認されるまで完了扱いにしない。

### 取り込んだスキルの出典

外部から取り込んだスキルの出典とライセンスは [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) に記録しています。

- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills): `interview-me`, `spec-driven-development`, `planning-and-task-breakdown`, `shipping-and-launch`（MIT）
- [deanpeters/Product-Manager-Skills](https://github.com/deanpeters/Product-Manager-Skills): `prioritization-advisor`（CC BY-NC-SA 4.0）
- [github/awesome-copilot](https://github.com/github/awesome-copilot): `incident-postmortem`, `impediment-prioritization`（MIT）

## 外部ツール（このリポジトリには含めない）

自作じゃないフル機能のフレームワークは、このリポジトリに取り込まず各CLIのplugin機構でそのままインストールする。
理由: [obra/superpowers](https://github.com/obra/superpowers) はSKILL.mdだけでなく自動発火用のhookも含めて動くため、
skillフォルダだけコピーするとその挙動が失われる。フル機能を活かすため公式plugin配布のまま使う。

- **[Superpowers](https://github.com/obra/superpowers)** — 開発方法論（brainstorm→plan→TDD→subagent実行）。手戻りコストが高い/規模の大きいプロジェクトで使う。
  ```
  /plugin marketplace add obra/superpowers-marketplace
  /plugin install superpowers@superpowers-marketplace
  ```
  判断基準は [[dev_methodology_by_project_weight]] 参照（AiRuu Inc.リポジトリのメモリ）。「〜作りたい」と言ったらデフォルトでこちらを使う。本当に軽いタスクだけこのリポジトリのオリジナルskillで完結させる。

- **[vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)** — Vercel公式。React/Next.jsのパフォーマンスルール集（`react-best-practices`）、UI/UXレビュー（`web-design-guidelines`）など。
  **LICENSEファイルがなく著作権はVercelに留保されている**ため、`github-triage`/`github-to-tickets`のように中身をコピー・書き換えて取り込むことはしない。Reactプロジェクトごとに公式インストーラーで直接入れる。
  ```
  npx skills add vercel-labs/agent-skills
  ```
