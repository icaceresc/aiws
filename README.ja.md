<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a><br>
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md"><b>日本語</b></a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hero-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-dark.svg" alt="AIWS 0.9.501、AI Work System：Human Driven, AI Powered, Evidence Verified。7 つの表示灯が点灯したコントロールパネル。" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="バージョン 0.9.501" src="https://img.shields.io/badge/version-0.9.501-AC009B?style=flat-square">
  <img alt="エージェント：Claude Code、Codex、Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="ホーム：Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Windows 11 でテスト済み" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="MIT ライセンス" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIWS — AI Work System

## 解決する問題

AI エージェントはコードを速く書きますが、証拠なしに「完了」と言い、範囲を外れ、セッションが変わるとすべてを忘れます。

AI Work System (AIWS) はあなたを AI エンジニアリングチームの CEO にします。すべてのミッションに書面の契約があり、すべての結果が証拠とともに戻ってきます。

そのコントロールは表示灯付きのアラームのように働きます。ただ存在するだけでなく、オンであることを見せてくれます。

AIWS は新しいアプリではありません。すでに使っているエージェント（Claude Code、Codex、Antigravity）にインストールされ、指示、Skills、いくつかの小さなフックを追加します。コマンドでは `aiews` と書きます。AIE の最初の製品です（AIE = Analytics, Intelligence and Engineering）。

旧称 AIEWS（0.9.300–0.9.500）：データフォルダ `~/.aiews`、プラグイン ID `aiews` と `aiews-continuity`、および Skill 名はその表記のまま維持されるため、既存のインストールはそのまま上書き更新されます。

## あなたの AI エンジニアリングチーム

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hierarchy-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-dark.svg" alt="4 つの階層：Human（CEO）、Head of Engineering（Strategic Companion プロファイル、Orca でのあなたの別名）、ミッションごとに 1 つの Project Orchestrator、そして Claude Code・Codex・Antigravity 上の Workers。Job Packet と GO は下へ、証拠と報告は上へ流れます。" width="600">
  </picture>
</p>

- 👤 **Human** — CEO。目標を決め、GO を出し、結果を受け入れます。
- 🧭 **Head of Engineering** — Orca（AIWS の公式ホーム）にあるあなたのメインボット。あなたとアイデアを育て、**Job Packet** を書き、あなたの GO の後に Orchestrator を 1 つ起動し、その報告を証拠と照らし合わせて確認します。<br>
  ⛔ *決してしないこと：* 作業を実行すること。
- 🗺️ **Project Orchestrator** — ミッションごとに 1 つ。計画を書き、**Smart Routing** で各 Worker を選び、証拠を検証します。<br>
  ⛔ *決してしないこと：* 範囲を広げること。
- 🛠️ **Workers** — 範囲の決まったタスクを 1 つ行い、ローカルで確認し、証拠付きで報告します。<br>
  ⛔ *決してしないこと：* 自分の作業を自分で受け入れること。

- **Head of Engineering** はプログラムではなく役割です。その役割に Orca のボットを 1 つ選びます（`install --orca-bot <name>`）。ボットはあなたが付けた名前のままです（例：Punky）。AIWS はこの役割をそのボットの *Strategic Companion* プロファイルとしてインストールします。
- **Job Packet**：ミッションの契約。目標、範囲、変えてよいものと変えてはいけないもの、チェック、停止条件、そしてあなたに残る決定（[テンプレート](deployment/orca/companion/job-packet-template.md)）。
- **Smart Routing**：タスクの種類ごとにエージェント、モデル、労力を提案する保守された表で、独立レビューは常に別のエージェントファミリーに割り当てます（[表](deployment/orca/smart-routing.md)）。経験則であり、測定された最適解ではありません。
- **3 つのエージェント**：Claude Code、Codex、Antigravity。OpenCode は 0.9.400 で削除されました。`plan` はその残りを任意の掃除として一覧表示し、何も変更しません。

## 表示灯付きのアラーム：動いていることを証明するセンサー

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/controls-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/controls-dark.svg">
    <img src="docs/controls-dark.svg" alt="7 枚のタイルが点灯したコントロールパネル：ガード、Evidence Loop、報告チェック、トークンメーター、継続性とメモリ、イベント記録 v1、回帰セット。それぞれに動いている証拠が付いています。" width="600">
  </picture>
</p>

各コントロールはただ存在するだけではありません。オンであることを見せてくれます。

- 🛡️ **ガード** — シェルコマンドの実行前に、環境の一覧表示、サンドボックスの無効化、Git フックの回避、名前によるプロセスの終了を拒否します。<br>
  💡 *表示灯：* `aiews-guard-canary` はガードが動いているときだけ応答を受けます。3 つのエージェントすべてでライブ確認済み。
- 🔁 **Evidence Loop** — 信頼済みのテストを別プロセスで実行し、すでに修正された不具合のために記録されたコントロールも実行します。実行されると、エージェントがテストを編集していても、対象の不具合が戻ってきたことを検出します。<br>
  💡 *表示灯：* 判定：PASS、REVIEW、FAIL。コントロールが登録されたリポジトリでは、FAIL がターンの終わりにエージェントへ警告します（時間のかかるチェックは後のターンで報告します）。任意の pre-commit ゲートは FAIL のコミットを拒否します（REVIEW は通過し、統合時にあなたが決めます）。
- 🧾 **報告チェック** — `aiews_report.py check` は Worker の申告（ファイル、コミット、push、PR）を Git と GitHub と比べ、Orchestrator が指定したテストコマンドを実行します。<br>
  💡 *表示灯：* 誰かが報告を読む前の判定：PASS、REVIEW、FAIL。
- 🔢 **トークンメーター** — `tools/token_meter.py` はエージェント自身のトランスクリプトから、セッションごと・Orca タスクごとのトークンを測ります。<br>
  💡 *表示灯：* 読めるセッションについて、Orca タスクごとに 1 行（タスク ID のないセッションはセッションごと）。Antigravity はゼロではなく UNKNOWN として別に報告されます。
- 🧠 **継続性とメモリ** — 計画は `project/` にディスク上で残り、学びは Agent Memory に残ります。AIWS のフックが動く場所では（Codex では `/hooks` の後だけ）、どのエージェントの新しいセッションも有効な計画とプロジェクトのメモリを持って始まります。開始時の予算に収まらない計画は、そのパスを示す警告に置き換えられます。<br>
  💡 *表示灯：* 毎ターンの終わりに、計画とコンテキストが食い違えばフックがエージェントに警告します。さらに `aiews_continuity.py check` は、ローカルのタグがあるリリースがまだ候補版と書かれていると失敗します（先に `git fetch --tags` を実行）。
- 📼 **イベント記録 v1** — ブラックボックス。イベントごとに 1 行：拒否、カナリア、判定、セッション開始。内容、コマンド、値、パスは含みません。<br>
  💡 *表示灯：* `~/.aiews/events/` の行。
- 🧪 **回帰セット** — すでに経験した失敗から作った 15 のテストケース：11 の回帰と、もともと正しかった動作の 4 つのコントロール（`evals/aiews-09500/regressions/run.py`）。<br>
  💡 *表示灯：* 0.9.500 では 15 件中 15 件が合格。0.9.400 では 4 つのコントロールだけが合格します。

## ミッションの流れ：最初から最後まで

```mermaid
flowchart TD
    A["💡 アイデア"] --> B["📝 Job Packet<br/>あなた + Head of Engineering"]
    B --> C(["✅ GO<br/>あなたの決定"])
    C --> D["🗺️ project/ の計画<br/>Project Orchestrator"]
    D --> E["🧭 Smart Routing<br/>エージェント・モデル・労力を選ぶ"]
    E --> F["🛠️ Workers<br/>それぞれ範囲の決まったタスク · ガード オン"]
    F --> G["🔍 証拠<br/>テスト · Evidence Loop · 報告チェック"]
    G --> H["👀 独立レビュー<br/>別のエージェントファミリー"]
    H --> I(["🏁 受け入れる<br/>または方向を変える"])
```

1. **Job Packet。** あなたと Head of Engineering がアイデアを契約にします。
2. **GO。** あなたが決めます。それまでは何も動きません。
3. **計画。** Orchestrator は計画を `project/plans/` に記録します。どのエージェントの別のセッションでも、そこから続けられます。
4. **ルーティングと作業。** Smart Routing が各タスクに合った Worker を選びます。AIWS のフックが動く場所では、ガードがすべてのシェルコマンドを確認します。
5. **証拠。** テストと Evidence Loop がコードを確認し、報告チェックが Worker の主張を Git と GitHub と比べます。
6. **レビュー。** 別ファミリーのエージェントが正確なコミットを読み取り専用でレビューします（[レビュアー向けブリーフ](deployment/orca/companion/reviewer-brief-template.md)）。
7. **あなたの判断。** 受け入れるか、方向を変えます。Job Packet があなたに留保したことは質問としてあなたに戻り、それ以外の決定は Job Packet が与える権限に従います。

## インストール、アップデート、ロールバック

**1 ステップでインストール。** リポジトリをクローンし（非公開です：`icaceresc/aiws` へのアクセスを依頼してください）、そのフォルダで Claude Code、Codex、Antigravity のいずれかを開いて *「Install AIWS」* と伝えます。エージェントは[INSTALL.md](INSTALL.md) に従い、必要なことだけを尋ね（例えばどの Orca ボットを Head of Engineering にするか）、インストールし、検証し、あなたにしかできない手順を渡します。

必要なもの：Git、Python 3.9 以上（Evidence Loop には 3.13）、サインイン済みの 3 つのエージェントのうち少なくとも 1 つ。

<details>
<summary>手動で</summary>

```text
git clone --branch v0.9.501 https://github.com/icaceresc/aiws.git
cd aiws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` は何も変更しません。`install` は検出したすべてのエージェントをバックアップ・適用・検証し（Codex はシステムのものと Orca のもの、すべての Codex ホームで）、あなたにしかできないことで終わります。`none` を Orca ボットの名前に置き換えると、そのボットが Head of Engineering になります。リポジトリを採用するには：`python -B deployment/setup/aiews_setup.py init --repo <path>`。
</details>

**Codex：アップデートのたびに `/hooks`。**

1. Codex で `/hooks` と入力します。
2. `aiews-continuity` のフックを信頼します。
3. 使っているすべての Codex ホーム（システムのものと Orca のもの）で繰り返します。
4. 開いているエージェントのセッションを再起動します。

プラグインのファイルを変更するアップデートのたびに、もう一度行ってください（0.9.501 は変更します）。それまでは Codex でガードは動かず、`verify` は `trust:codex` を MANUAL と表示します。

**アップデート**（自分のクローンから）。`none` を Orca ボットの名前に置き換えると、その Head of Engineering プロファイルも更新されます。`none` は Orca がないとき、またはボットを選んでいないときだけ使います：

```text
git fetch --tags
git checkout v0.9.501
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

**ロールバック。** `install` は最後に、それを取り消すコマンド（`To undo this install`）を、必要な場合は Codex ホーム付きで表示します。それを実行してください。0.9.400 に戻すには、アップグレードの各 apply について `rollback --backup <id>` を逆順に、それぞれ `install` が表示した `CODEX_HOME` で実行し、その後 `v0.9.400` のチェックアウトから `verify` を実行します。

<details>
<summary>Agent Memory：一時停止、取り消し、移動</summary>

- 一時停止：`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable`（`enable` で元に戻ります）。以下のコマンドも同じ接頭辞で実行します。
- 忘れられたメモリや merge で吸収されたメモリを戻す：`history` の後 `restore <id>`（merge が残したメモリに加えた変更はそのまま残ります）。`~/.aiews/memory/backups/` の自動スナップショットを import すると、ストア全体が置き換わります。
- 別のコンピューターへ移す：`export --out <file>`（`<file>.json` も書き出します）の後、両方のファイルをコピーし、移動先で `import --merge <file>` を実行します。`--merge` なしの `import` は（コピーを保存した後）ストアを置き換えます。

詳しくは [deployment/continuity](deployment/continuity/README.md)。
</details>

## 0.9.501 の新機能：再び AI Work System、最新の Smart Routing

0.9.500 を土台にした小さなパッチリリースです。コントロールは同じです。

- **AI Work System (AIWS)。** 製品は元の名前を取り戻します。識別子とデータフォルダはそのまま残るため、アップデートに移行作業は不要です。
- **実カタログに基づく Smart Routing。** ルーティング表は、インストールされた各エージェントが今日提供するモデル（Claude Code、Codex、Antigravity）に従い、エージェントが報告する 5 時間枠と週間枠の余力を読み取り（`orca account list`、`agy -p /usage`）、それ以外は UNKNOWN と記録します。

詳細：[0.9.501 リリースノート](distribution/RELEASE-0.9.501.md)。

## 0.9.500 の新機能：動いていることが見えるコントロール

0.9.400 はコントロールを動かしました。0.9.500 はそれが動いていることを見せます。さらに誤った判定をなくします。

- **本物の Codex 信頼。** `verify` は Codex が実際に信頼した内容を確認するため、変更されたプラグインは誤った PASS ではなく MANUAL と表示されます。
- **ガードのカナリア。** `aiews-guard-canary` は、モデルに関係なく、あるチャネルでガードが動いていることを証明します。
- **より公正な報告チェック。** 報告の本文中の 16 進数が誤った FAIL を生まなくなりました。リモートにだけあるブランチは正確な ref で読みます。
- **回帰セット。** すでに経験した失敗から作った 15 のテストケース（11 の回帰、4 つのコントロール）を、0.9.400 と候補版に対して実行します。
- **クローズチェック。** ローカルのタグがあるリリースがまだ候補版と書かれていると `aiews_continuity.py check` が失敗します（先に `git fetch --tags` を実行）。
- **イベント記録 v1。** `~/.aiews/events/events-v1.jsonl` にあるローカルのブラックボックス。
- **レビュアー向けブリーフ。** すべての独立レビューは 1 つのテンプレートから始まります：読み取り専用、正確な SHA、まず報告チェック。

詳細と測定値：[0.9.500 リリースノート](distribution/RELEASE-0.9.500.md)。以前のバージョン：[リリース](https://github.com/icaceresc/aiws/releases) と [distribution/](distribution/)。

## 正直な制限

- **ガードはサンドボックスではなく経験則です。** 既知のコマンドとそのよくある変種を止めますが、意図的なスクリプトは止められません。Windows ではシェルコマンドごとに約 200 ms かかります。
- **Codex には `/hooks` が必要です。** 各 Codex ホームで、プラグインのファイルを変更するアップデートのたびに再度必要です。
- **ライブ確認は部分的です。** カナリアは 3 つのエージェントすべてでライブ確認されました（Codex は隔離されたホームで）。クローズチェックとイベント記録はテストで証明されていますが、まだすべてのエージェントでライブ確認されていません。
- **イベント記録はイベントを落とすことがあります**（ロックが取られている、ディスクエラー、AIWS ホームがない）。AIWS はそれを決して読まず、コントロールを止めることもありません。
- **Agent Memory は実験的です。** エージェントがメモリを保存・使用するかはモデル次第です。メモリはコンピューター間で同期されません。
- **Smart Routing は経験則です。** 測定された節約はありません。
- **試したのは Windows 11 だけです。** macOS と Linux のセッションは試していません。
- 正しい結果や完全な自律は約束しません。エージェントは今でも間違えることがあります。AIWS はその作業を範囲のある、見える、検証できるものにします。

## リンク

- **はじめに：** [INSTALL.md](INSTALL.md) · [0.9.501 リリースノート](distribution/RELEASE-0.9.501.md)
- **チームの働き方：** [Worker Core](worker/aiews-worker.md) · [オーケストレーション](skills/aiews-orchestration/SKILL.md) · [Head of Engineering のプロファイル](deployment/orca/companion/README.md) · [Job Packet テンプレート](deployment/orca/companion/job-packet-template.md) · [Smart Routing](deployment/orca/smart-routing.md) · [レビュアー向けブリーフ](deployment/orca/companion/reviewer-brief-template.md)
- **コントロール：** [ガード、継続性、メモリ、イベント記録](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) · [回帰セット](evals/aiews-09500/regressions/README.md) · [トークンメーター](tools/token_meter.py)
- **公式ホーム Orca：** [Orca](https://github.com/stablyai/orca) · [Orca での AIWS](deployment/orca/README.md) · [Orca への要望](deployment/orca/orca-requests.md)

<details>
<summary>10 の Skills</summary>

- [aiews-orchestration](skills/aiews-orchestration/SKILL.md) — アイデアを範囲のある、検証済みのミッションにする
- [aiews-development](skills/aiews-development/SKILL.md) — ソフトウェアの構築、デバッグ、レビュー、テスト
- [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) — 運用、デプロイ、信頼性
- [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) — 防御的セキュリティ：脅威モデル、アクセスレビュー、ハードニング
- [data-analysis](skills/data-analysis/SKILL.md) — 指標、ダッシュボード、BI
- [data-dictionary](skills/data-dictionary/SKILL.md) — ソースデータの意味：粒度、時間、系譜
- [data-engineering](skills/data-engineering/SKILL.md) — パイプライン、データモデル、データ品質
- [data-science](skills/data-science/SKILL.md) — 実験、統計的推論、予測モデル
- [presentation-design](skills/presentation-design/SKILL.md) — 証拠から作るプレゼンテーション
- [skill-engineering](skills/skill-engineering/SKILL.md) — Skills の作成と保守
</details>

> **Make it exist. Make it work. Make it better.**
>
> Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad
>
> *官僚主義なき厳密さ · 完璧主義なき卓越 · 無責任なき自律*

**クレジットとライセンス。** AIWS：[MIT ライセンス](LICENSE)。国旗アイコン：[lipis/flag-icons](https://github.com/lipis/flag-icons)（[MIT](docs/flags/LICENSE)）。Project Persistence は [Planning with Files](https://github.com/OthmanAdi/planning-with-files)（MIT）のアイデアを取り入れています。Agent Memory は [Engram](https://github.com/Gentleman-Programming/engram)（MIT）に着想を得ました。AIWS はそれに依存せず、そのコードも含みません。
