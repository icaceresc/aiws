<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md"><b>日本語</b></a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.202 The Software Garden：Human、Orchestrator、Workers と、それらに共通する Project Persistence、Agent Memory、Evidence Loop" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS は、プロバイダーに依存しない AI エージェントとの働き方です。目標を決め、判断を持つのはあなたです。
オーケストレーターのエージェントが目標を範囲の明確な作業に分け、実行エージェント（Claude Code、Codex、
Antigravity、OpenCode）が作業して証拠を返します。すでに使っているエージェントに、指示・Skills・小さな
フックとしてインストールされます。新しいアプリやサービスではありません。

## しくみ

```text
Human ──目標・制約・判断──▶ Orchestrator ──範囲を定めた Job Packet──▶ Workers
  ▲                                                                    │
  └──────────── 証拠付きの結果：テスト、差分、レポート ◀───────────────┘
```

3 つの機能が、すべてのセッションとすべてのエージェントの下で動きます（**Software Garden**）：

| | 何をしてくれるか |
|---|---|
| **Project Persistence** | 各リポジトリが `project/` にコンテキストと進行中の計画を保持します。どのエージェントの新しいセッションも、決まったことと次にやることを知った状態で始まります。 |
| **Agent Memory** *（実験的）* | コンピューターごとに 1 つのローカル SQLite ストア。エージェントはセッション開始時にプロジェクトの学びを思い出し、実作業の後に新しい学びを保存し、重複の統合や古い内容の修正・忘却で整理します。すべて記録され元に戻せます。完全な削除ができるのはあなただけです。 |
| **Evidence Loop** | 信頼済みテストを別プロセスで実行する検証器です。エージェントがテストを編集していても、記録済みの不具合を再発させる変更を拒否します。 |

その下に 2 つの基盤があります。**Orchestration**（計画し、適切なエージェント・モデル・労力を選び、検証する）と
**Worker Core**（調査、実装、確認、報告）です。さらに開発、インフラ、セキュリティ、データ、プレゼンテーション
向けの 10 個の専門 Skills があります。

## 対応エージェント

0.9.202 の実セッションで動作を確認した内容：

| エージェント | Worker Core と Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | はい | 自動 | 自動 |
| Codex（Orca 管理アカウントを含む） | はい | `/hooks` でフックを一度信頼した後は自動 | `/hooks` の後は自動 |
| Antigravity | はい | 自動 | 自動（サンドボックスのため保存は小さなキューを経由） |
| OpenCode | はい | 自動（ターン終了時の確認は次のターンで届く） | コマンドラインのみ |

[Orca](https://github.com/stablyai/orca) は任意です。ワークスペースと管理されたワーカーを追加します。ChatGPT は、あなたが
ChatGPT 上でアップロードする AIWS プラグインを通じて同じ Skills を使えます。

## クイックスタート

Git、Python 3.9 以降（Evidence Loop には 3.13）、およびサインイン済みの上記エージェントが 1 つ以上必要です。
リポジトリは非公開のため、アクセス権が必要です。

```text
git clone --branch v0.9.202 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
python -B deployment/setup/aiws_setup.py apply --yes
python -B deployment/setup/aiws_setup.py verify
```

`plan` は何も変更せず、エージェントごとに何をインストールするかを表示します。`apply` は先にバックアップを取り、
ロールバック ID を表示します。その後、エージェントの新しいセッションを開始してください。Codex では一度だけ
`/hooks` と入力し、`aiws-continuity` のフックを信頼します。エージェントに「INSTALL.md に従って AIEWS を
インストールして」と頼むこともできます。詳細：[INSTALL.md](INSTALL.md)。

リポジトリの採用：`python -B deployment/setup/aiws_setup.py init --repo <パス>`。

## 作業の一日

1. Claude Code に「テストを通して。コミットはしないで」と伝えます。
2. `project/` の計画とこのプロジェクトの記憶を読み、コードを直し、テストを実行して報告します。
3. 終える前に、次のセッションが再発見しなければならないことを保存します：
   `[aa7f238a] ショップの規約：DSN は SHOP_DB_DSN から、金額は Decimal のセント、タイムスタンプは UTC`。
4. 翌日、Orca の Codex セッションが返金の作業を受け取ります。その記憶と、別のエージェントが記録した
   未決のビジネスルールを見つけ、欠けている詳細を作り上げずにあなたに質問します。
5. 誰かが `SHOP_DB_DSN` を改名した後、次のエージェントは記憶がコードと合わなくなったことに気づきます。
   記憶を置き換え、重複を統合し、そのことを報告します。
6. 後の変更が記録済みの不具合を再発させると、テストまで編集されていても Evidence Loop がそれを拒否します。

手順 1〜5 は 0.9.202 検証の実セッションに基づきます（[レポート](evals/aiews-09202-13/REPORT.md)）。手順 6 は検証器自身の
テストスイートとリリース時の確認で確かめています。

## 私たちの働き方

> **Make it exist. Make it work. Make it better.**
>
> **厳密さ**、官僚主義なしに · **卓越**、完璧主義なしに · **自律**、無責任なしに

## 制限事項

- Agent Memory は**実験的**です。エージェントが保存するか、学びをどこまで細かく分けるか、記憶を使うかは
  モデル次第です。エージェントは自分の判断で記憶を忘れることがあります。記録され元に戻せますが、誤った忘却は
  誰かが復元するまでその記憶を隠します。
- Codex は、使用する各 Codex ホームで `/hooks` によってフックを信頼した後、またフックファイルが変わるたびに
  信頼し直した後にのみ、フックを実行します。
- 記憶はコンピューター間で同期されません。エクスポートとインポートで移します。プロジェクトごとのスコープは
  1 人のユーザーのための約束事であり、セキュリティ境界ではありません。
- 正しい結果、完全な自律、測定された節約は約束しません。エージェントは間違えることがあります。AIEWS は
  その作業を範囲が明確で、見えて、検証できるものにします。検証シナリオごとに実行は 1 回、統計なし。
  Windows 11 で検証済み。

## 復旧とロールバック

- **Agent Memory を一時停止**：`python -B ~/.aiws/channels/claude/aiws-continuity/hooks/aiews_memory.py disable`（`enable` で元に戻す）。
- **記憶の変更を取り消す**：`aiews_memory.py history` の後に `restore <id>`、または `~/.aiws/memory/backups/` の
  自動スナップショットを `import`。
- **別のコンピューターへ移行**：`aiews_memory.py export --out <ファイル>`、移行先で `import <ファイル>`。
- **インストールを取り消す**：`python -B deployment/setup/aiws_setup.py rollback`（apply 1 回につき 1 回）。
- **0.9.201 に戻す**：`git checkout v0.9.201` の後に `python -B deployment/setup/aiws_setup.py apply --yes`。記憶は `~/.aiws/memory/` に残ります。

詳しくは[リリースノート](distribution/RELEASE-0.9.202.md)と [deployment/continuity](deployment/continuity/README.md) を参照してください。

## リポジトリの中身

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) ·
[Project Persistence と Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[ディストリビューション](distribution/README.md)

## クレジットとライセンス

- AIEWS：[MIT ライセンス](LICENSE)。技術的な識別子は `ai-work-system` のままなので、既存のプラグインと
  インストールはそのまま動作します。
- 国旗アイコン：[lipis/flag-icons](https://github.com/lipis/flag-icons)、[MIT ライセンス](docs/flags/LICENSE)。
- Project Persistence は [Planning with Files](https://github.com/OthmanAdi/planning-with-files)（MIT）のアイデアを応用しています。[deployment/continuity](deployment/continuity/README.md#provenance) を参照。
