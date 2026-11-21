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
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.300 AIE 初のプロダクト：Human、Orchestrator、Workers と、それらに共通する Project Persistence、Agent Memory、Evidence Loop" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS は AIE（AIE = Analytics, Intelligence and Engineering）の最初のプロダクトで、信頼でき検証可能な結果を
生み出す AI ワークシステムです。プロバイダーに依存しない AI エージェントとの働き方で、目標を決め、判断を持つのは
あなたです。オーケストレーターのエージェントが目標を範囲の明確な作業に分け、実行エージェント（Claude Code、Codex、
Antigravity、OpenCode）が作業して証拠を返します。すでに使っているエージェントに、指示・Skills・小さな
フックとしてインストールされます。新しいアプリやサービスではありません。

## しくみ

```text
Human ──目標・制約・判断──▶ Orchestrator ──範囲を定めた Job Packet──▶ Workers
  ▲                                                                    │
  └──────────── 証拠付きの結果：テスト、差分、レポート ◀───────────────┘
```

Orca では Orchestrator 側が 2 つの役割に分かれます。**Strategic Companion**（Orca のボット）があなたの
アイデアを練り上げて Job Packet を書き、ミッションごとに 1 つの **Project Orchestrator** がそれを実行します
（[Orca での拠点](deployment/orca/README.md)を参照）。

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

0.9.202 の実セッションで動作を確認した内容（0.9.300 は機能を維持し、プラグイン名を変更します）：

| エージェント | Worker Core と Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | はい | 自動 | 自動 |
| Codex（Orca 管理アカウントを含む） | はい | `/hooks` でフックを一度信頼した後は自動 | `/hooks` の後は自動 |
| Antigravity | はい | 自動 | 自動（サンドボックスのため保存は小さなキューを経由） |
| OpenCode | はい | 自動（ターン終了時の確認は次のターンで届く） | コマンドラインのみ |

## Orca での拠点

[Orca](https://github.com/stablyai/orca) は AIEWS の公式な拠点であり、主要なチャネルです。Orca がエージェントの CLI を
起動し、それぞれがインストーラーの配置した AIEWS プラグインと Worker Core を読み込むので、Orca のすべてのボット、
オーケストレーター、ワーカーが Orca 固有のコードなしで AIEWS を使えます。Core は可搬性を保ち、Orca なしでも同じように動きます。

```text
Human（CEO：判断し、責任を負う）
  └─ Strategic Companion（あなたが設定する Orca のボット。短い SOUL ブロックで採用）
       └─ Project Orchestrator（ミッションごとに 1 つの Orca ワーカー）
            └─ Workers（Claude Code、Codex、Antigravity、OpenCode）
```

Companion は Job Packet を書き、各判断を Needs-you ボタン付きのアイテムに載せ、あなたの GO の後にミッションごとに
ちょうど 1 つの Orchestrator を委任し、そのゲートの質問に答え、報告を証拠と突き合わせて確認します。作業そのものは
決して実行しません。**Smart Routing** の表（保守される経験則）が、作業の種類ごとにエージェント、モデル、労力、
セッションを提案します。ガイド：[deployment/orca](deployment/orca/README.md) ·
[Companion プロファイル](deployment/orca/companion/README.md) · [Smart Routing](deployment/orca/smart-routing.md)。

## クイックスタート

Git、Python 3.9 以降（Evidence Loop には 3.13）、およびサインイン済みの上記エージェントが 1 つ以上必要です。
リポジトリは非公開のため、アクセス権が必要です。

```text
git clone --branch v0.9.300 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B deployment/setup/aiews_setup.py apply --yes
python -B deployment/setup/aiews_setup.py verify
```

`plan` は何も変更せず、エージェントごとに何をインストールするかを表示します。`apply` は先にバックアップを取り、
ロールバック ID を表示します。その後、エージェントの新しいセッションを開始してください。Codex では一度だけ
`/hooks` と入力し、使用する各 Codex ホームで `aiews-continuity` のフックを信頼します。Codex で 0.9.203 から更新する場合は、信頼した後にもう一度 `apply --agents codex --yes` を実行して 0.9.203 のプラグインを退役させます（Orca では Codex のホームが 2 つあります。順序は INSTALL.md にあります）。エージェントに「INSTALL.md に従って AIEWS を
インストールして」と頼むこともできます。詳細：[INSTALL.md](INSTALL.md)。

リポジトリの採用：`python -B deployment/setup/aiews_setup.py init --repo <パス>`。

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
  信頼し直した後にのみ、フックを実行します（0.9.300 でフックの名前が変わったため、信頼し直してください）。
- Smart Routing は経験則であり、最適性や節約は測定されていません。Orca に関する記述は Orca 1.4.265 で確認したもので、
  Orca とともに変わる可能性があります。
- 記憶はコンピューター間で同期されません。エクスポートとインポートで移します。プロジェクトごとのスコープは
  1 人のユーザーのための約束事であり、セキュリティ境界ではありません。
- 正しい結果、完全な自律、測定された節約は約束しません。エージェントは間違えることがあります。AIEWS は
  その作業を範囲が明確で、見えて、検証できるものにします。検証シナリオごとに実行は 1 回、統計なし。
  Windows 11 で検証済み。

## 復旧とロールバック

- **Agent Memory を一時停止**：`python -B ~/.aiews/channels/claude/aiews-continuity/hooks/aiews_memory.py disable`（`enable` で元に戻す）。
- **記憶の変更を取り消す**：`aiews_memory.py history` の後に `restore <id>`、または `~/.aiews/memory/backups/` の
  自動スナップショットを `import`。
- **別のコンピューターへ移行**：`aiews_memory.py export --out <ファイル>`、移行先で `import <ファイル>`。
- **インストールを取り消す**：`python -B deployment/setup/aiews_setup.py rollback`（apply 1 回につき 1 回）。
- **0.9.203 に戻す**：すべての apply について、逆順で `python -B deployment/setup/aiews_setup.py rollback --backup <id>` を実行し（Orca のホームの apply には同じ `CODEX_HOME` で）、その後 `verify` を実行します。順序を外れたロールバックはセットアップが拒否し、次のバックアップとその `CODEX_HOME` を `NEXT` として表示します。v0.9.203 のチェックアウトから再インストールしても 0.9.300 は元に戻りません。そのインストーラーは `aiws-local` しか管理しないため、2 つのプラグインセットが両方有効なままになります。`~/.aiws` にある 0.9.203 のストアはそのままです。0.9.300 で書かれた記憶を持ち帰るには、`aiews_memory.py export --out <ファイル>` の後に `import --merge <ファイル>` を実行します（単純な `import` はストアを置き換えるので使わないでください）。`~/.aiws` を削除するかどうかはあなたが決めます。

詳しくは[リリースノート](distribution/RELEASE-0.9.300.md)と [deployment/continuity](deployment/continuity/README.md) を参照してください。

## リポジトリの中身

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence と Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[ディストリビューション](distribution/README.md)

## クレジットとライセンス

- AIEWS：[MIT ライセンス](LICENSE)。0.9.203 まではリポジトリとプラグインの名前が `ai-work-system` でした。
  0.9.300 で改名します（[リリースノート](distribution/RELEASE-0.9.300.md)を参照）。
- 国旗アイコン：[lipis/flag-icons](https://github.com/lipis/flag-icons)、[MIT ライセンス](docs/flags/LICENSE)。
- Project Persistence は [Planning with Files](https://github.com/OthmanAdi/planning-with-files)（MIT）のアイデアを応用しています。[deployment/continuity](deployment/continuity/README.md#provenance) を参照。
