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
    <img src="docs/hero-light.svg" alt="AIE-WS 0.9.500、AIE Work System：Human Driven、AI Powered、Evidence Verified" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Version 0.9.500" src="https://img.shields.io/badge/version-0.9.500-AC009B?style=flat-square">
  <img alt="Home: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Agents: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Ten Skills" src="https://img.shields.io/badge/Skills-10-0338E0?style=flat-square">
  <img alt="Tested on Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIE-WS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIE-WS は AIE（AIE = Analytics, Intelligence and Engineering）の最初のプロダクトで、AI エージェントと
信頼でき検証可能な結果を生み出すための働き方です。目標を決め、判断を持つのはあなた。エージェントは範囲の
明確な作業を行い、証拠でそれを示します。すでに使っているエージェント（Claude Code、Codex、Antigravity）に、
指示・Skills・小さなフックとしてインストールされます。新しいアプリやサービスではありません。
コマンドやファイル名では `aiews` と表記し、リポジトリ名は `aie-ws` です。

**1 分でわかる要点：**

- **あなたが決める。** あなたの GO なしに重要なことは何も起きず、結果を受け入れるのもあなたです。
- **エージェントは範囲の明確なタスクで働く。** どのミッションにも、目標・制限・チェックを書いた契約があります。
- **約束ではなく証拠。** すべての結果は、テスト、差分、確認できるレポートとともに戻ってきます。

## 役割分担

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-light.svg" alt="4 つの階層：Human（CEO、決定し、責任を負う）、Strategic Companion（Job Packet を書き、自らは実行しない Orca のボット）、ミッションごとに 1 つの Project Orchestrator、そして Workers。証拠付きのレポートが上へ戻る。" width="680">
  </picture>
</p>

| 役割 | すること | 決してしないこと |
|---|---|---|
| **Human** | CEO。目標を設定し、決定し、GO を出し、結果を受け入れる。責任を負う。 | — |
| **Strategic Companion** | あなたが設定する Orca のボット。あなたとアイデアを練り上げ、**Job Packet**（ミッションの契約）を書き、判断のたびにボタンで確認し、あなたの GO の後に Orchestrator を 1 つ起動し、そのレポートを証拠と照らして確認して結果を伝える。 | 作業を実行すること。 |
| **Project Orchestrator** | ミッションごとに 1 つ。計画を書き、各タスクに適した Worker を選び、監督し、証拠を検証する。ゲートごとに Companion に確認する。 | 範囲を広げること。あなたと直接話すこと。 |
| **Workers** | Claude Code、Codex、Antigravity。範囲の明確なタスクを 1 つ行い、ローカルで確認し、証拠付きで報告する。 | 自分の作業を自分で受け入れること。 |

**Head of Engineering と、Orca でのあなた自身の名前。** メインのボットは Head of Engineering の役割を担い、AIEWS の Strategic Companion プロファイルを使います。Orca ではあなたが選んだ名前（例：Punky）で表示されます。これは `install --orca-bot <name>` で指定したボットのことで、新しい設定項目ではありません。名前・性格・設定はあなたのものです。AIE-WS が提供するのは役割であり、アイデンティティではありません。より広い階層（専門リード）はHuman の未決定事項であり、このバージョンには含まれません。

## ミッションの流れ

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/mission-loop-dark.svg">
    <img src="docs/mission-loop-light.svg" alt="4 ステップのループ：1 Job Packet、2 GO、3 Orchestration、4 Report。その後、次のミッションが再び 1 から始まる。" width="680">
  </picture>
</p>

1. **Job Packet。** あなたと Companion がアイデアを契約にします：目標、範囲、変更してよいこと・いけないこと、
   チェック、そしてあなたの手に残す判断。
2. **GO。** あなたが決めます。これより前には何も実行されません。
3. **Orchestration。** Orchestrator が計画をリポジトリに記録し、Workers を起動し、その証拠を検証し、
   重要な判断はすべて質問として上に戻します。
4. **Report。** 証拠は Workers → Orchestrator → Companion → あなたへと上がっていきます。あなたは受け入れるか、
   方向を変え、次のミッションは新しい Job Packet から始まります。

## Software Garden

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/software-garden-dark.svg">
    <img src="docs/software-garden-light.svg" alt="Orca は公式の拠点であり主要チャネル。エージェントの Claude Code、Codex、Antigravity は Orca なしでも動く。その下に、持ち運べる AIE-WS Core：Project Persistence、Agent Memory、Evidence Loop、Orchestration、Smart Routing、10 個の Skills。" width="680">
  </picture>
</p>

Software Garden は、すべてのセッションとすべてのエージェントの下で育つものすべてです。どのエージェントでも
同じ Core で、Orca にも、モデルにも、プロバイダーにも依存しません。

| 部品 | あなたにとっての役割 |
|---|---|
| **Project Persistence** | 各リポジトリはコンテキストと進行中の計画を `project/` に保持します。どのエージェントの新しいセッションも、何が決まり、次に何をするかを把握した状態で始まります。 |
| **Agent Memory** *(実験的)* | コンピューターごとに 1 つのローカルストア。エージェントはセッション開始時にプロジェクトの学びを思い出し、実作業の後に新しい学びを保存し、ストアを整理します。すべて記録され元に戻せます。完全に削除できるのはあなただけです。 |
| **Evidence Loop** | 信頼できるテストを別プロセスで実行する検証器。エージェントがテストを編集していても、記録済みの不具合を再発させる変更は拒否します。 |
| **Orchestration** | アイデアを範囲の明確なミッションに変えます：計画、委任、検証。Companion と Orchestrator が使います。 |
| **Smart Routing** | タスクの種類ごとに、エージェント・モデル・effort・セッションを提案する、保守されたテーブル。ヒューリスティックであり、測定された最適解ではありません。 |
| **Worker Core** | すべてのエージェントが従う共通ルール：調べる、実装する、確認する、報告する、そして自分のものではない判断では止まる。 |
| **Ten Skills** | 専門的なノウハウで、タスクが必要とするときに読み込まれます（下記）。 |

| Skill | 用途 |
|---|---|
| [aiews-orchestration](skills/aiews-orchestration/SKILL.md) | アイデアを、範囲が明確で検証されたミッションに変える |
| [aiews-development](skills/aiews-development/SKILL.md) | ソフトウェアの構築、デバッグ、レビュー、テスト |
| [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) | 運用、デプロイ、信頼性 |
| [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) | 防御的セキュリティ：脅威モデル、アクセスレビュー、ハードニング |
| [data-analysis](skills/data-analysis/SKILL.md) | 指標、ダッシュボード、BI |
| [data-dictionary](skills/data-dictionary/SKILL.md) | ソースデータの意味：粒度、時間、リネージ |
| [data-engineering](skills/data-engineering/SKILL.md) | パイプライン、データモデル、データ品質 |
| [data-science](skills/data-science/SKILL.md) | 実験、統計的推論、予測モデル |
| [presentation-design](skills/presentation-design/SKILL.md) | 証拠に基づくプレゼンテーション |
| [skill-engineering](skills/skill-engineering/SKILL.md) | Skills の作成と保守 |

## Orca がホーム

[Orca](https://github.com/stablyai/orca) は AIE-WS の公式の拠点であり主要チャネルです。Orca がエージェント CLI を
起動し、各エージェントはインストーラーが配置した AIE-WS のプラグインと Worker Core を読み込むので、Orca の
ボット、オーケストレーター、ワーカーはすべて、Orca 固有のコードなしで AIE-WS を使えます。Companion は
あなたの判断に Orca のボット項目を、ミッションに Orca のワーカーを使います。

Core は持ち運べます。Orca がなくても同じエージェントが同じように動き、どのエージェントでも、お使いの
チャネルで Companion や Orchestrator の役割を担えます。

ガイド：[Orca](deployment/orca/README.md) · [Companion プロファイル](deployment/orca/companion/README.md) ·
[Job Packet テンプレート](deployment/orca/companion/job-packet-template.md) · [Smart Routing](deployment/orca/smart-routing.md) ·
[Orchestrator ループ](skills/aiews-orchestration/references/orca-loop.md)

## 対応エージェント

0.9.202 の実際のセッションで動作を確認できた内容です（0.9.300 は機能を維持し、プラグイン名を変更しています）：

| エージェント | Worker Core と Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | あり | 自動 | 自動 |
| Codex（Orca 管理のアカウントも） | あり | `/hooks` でフックを信頼すると自動（プラグインのファイルを変える更新のたびに再度必要） | `/hooks` の後は自動 |
| Antigravity | あり | 自動 | 自動（サンドボックスのため、保存は小さなキューを経由） |

## ある 1 日の作業

1. Claude Code にこう伝えます：*"Make the test suite pass. Don't commit."*
2. `project/` の進行中の計画とこのプロジェクトの記憶を読み、コードを直し、テストを実行して報告します。
3. 終わる前に、次のセッションが改めて見つけ直すことになる内容を保存します：
   `[aa7f238a] Shop conventions: the DSN comes from SHOP_DB_DSN, money in Decimal cents, UTC timestamps`。
4. 翌日、Orca の Codex セッションが返金のタスクを受け取ります。その記憶と、別のエージェントが記録した
   未確定のビジネスルールを見つけ、足りない詳細を勝手に作らずにあなたに尋ねます。
5. 誰かが `SHOP_DB_DSN` の名前を変えた後、次のエージェントは、記憶がもうコードと合っていないことに気づきます。
   記憶を置き換え、重複をマージし、そのことをレポートに書きます。
6. 後の変更が記録済みの不具合を再発させようとすると、テストも編集されていても、Evidence Loop が拒否します。

手順 1〜5 は 0.9.202 の検証での実際のセッションに基づきます（[レポート](evals/aiews-09202-13/REPORT.md)）。手順 6 は
検証器自身のスイートとリリースチェックで確認されています。

## 0.9.500 の新機能：動いていることが見えるコントロール

0.9.400 でコントロールが自ら動くようになりました。0.9.500 では動いていることを示し、正しく判定させます。

- **Codex の本当の信頼。** `verify` は Codex が信頼した内容を確認します。プラグインのファイルを変える更新の後は、誤った PASS ではなく、各 Codex ホームで `/hooks` が必要だと伝えます。
- **ガードの生存確認。** `aiews-guard-canary` コマンドで、そのチャネルでガードが動いていることを証明します。Claude Code、Codex、Antigravity でライブ確認済みです。
- **より公正なレポートチェック。** レポート本文の 16 進数で誤った FAIL になることはなくなりました。内容のハッシュは通り、本文がコミットと呼ぶ未知の ID は REVIEW になり、宣言されたコミット（`--commits`）、push、PR、テストが偽なら引き続き FAIL です。リモートだけのブランチは正確な ref で読みます。
- **回帰テストセット。** これまでに起きた失敗を、0.9.400 と候補版に対してテストとして実行します。
- **クローズチェック。** タグ付きリリースがまだ候補版と書かれていると `aiews_continuity.py check` が失敗します。`plan` は古い OpenCode の残りを任意の掃除として一覧表示します。
- **ローカルのイベント記録。** コントロールが行ったこと（拒否、カナリア、判定、セッション開始）を、内容・コマンド・値を含まない閉じたメタデータとして `~/.aiews/events/` に記録します。
- **レビュー用ブリーフ。** 独立レビューは 1 つのテンプレートから始めます：読み取り専用、正確な SHA、まずレポートチェック。

詳細と測定：[リリースノート](distribution/RELEASE-0.9.500.md)。

## 0.9.400 の新機能：自ら働くコントロール

強いガイドから、実際に働くセンサーへ。あなたの働き方は変わりません。

- **セキュリティガード。** 環境変数を一覧する、サンドボックスを無効にする、Git フックを飛ばす、名前でプロセスを止めるコマンドは、実行前に拒否されます（Claude Code、Codex、Antigravity）。ほかの経路で表示された認証情報はターンの終わりに報告されます。
- **タスクごとのコスト。** `tools/token_meter.py` がエージェント自身のトランスクリプトから、セッションごと・Orca タスクごとのトークンを測ります。ベースライン付きです。
- **ライブ Evidence Loop。** コントロールにした過去のエラーが戻るコミットを止め（pre-commit ゲート）、ターンの終わりに警告します。CI だけではありません。
- **検証されたレポート。** `aiews_report.py check` が、Worker の申告（ファイル、コミット、push、PR、チェック）を、誰かがレポートを読む前に Git と GitHub と照合します。
- **軽いセッション。** セッション開始時のテキストを削減。Orca にしか直せない点は要望として記録しました（[orca-requests.md](deployment/orca/orca-requests.md)）。

詳細と測定：[リリースノート](distribution/RELEASE-0.9.400.md)。

## インストール：エージェントに頼む

1. **アクセス権を取得します。** リポジトリは非公開です。`icaceresc/aie-ws` へのアクセスを依頼し、クローンします：

   ```text
   git clone https://github.com/icaceresc/aie-ws.git
   ```

2. **そのフォルダでエージェントを開き**（Claude Code、Codex、Antigravity）、こう伝えます：*「AIEWS をインストールして」*。
3. **あとはエージェントが進めます。** 必要なことだけを尋ね（たとえば、どの Orca bot を Strategic Companion にするか）、インストールして検証し、あなたにしかできないこと（Codex のフックを信頼するなど）の短い一覧を渡します。エージェントが従う手順：[INSTALL.md](INSTALL.md)。

## インストール

Git、Python 3.9 以降（Evidence Loop には 3.13）、そしてサインイン済みの対応エージェントが少なくとも 1 つ必要です。
リポジトリは非公開なので、アクセス権が必要です。

```text
git clone --branch v0.9.500 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` は何も変更せず、各エージェントに何をインストールするかを一覧表示します。`install` は、検出した各エージェントを（Codex はすべての Codex ホーム、つまりシステムのものと Orca のもので）
バックアップし、適用し、検証します。適用ごとにロールバック ID を表示し、あなたにしかできない作業の一覧で終わります。
その後、新しいエージェントセッションを開始してください。Codex では `/hooks` を入力し、`aiews-continuity` のフックを信頼します。
使っているすべての Codex ホームで必要で、そのプラグインのファイルを変える AIEWS の更新のたびに再度必要です（今回の更新も該当します）。エージェントにこう頼むこともできます：
*"Install AIEWS following INSTALL.md"*。詳細：[INSTALL.md](INSTALL.md)。コマンドの `none` を Orca のボット名に置き換えると、そのボットが Head of Engineering になります。

リポジトリを導入するには：`python -B deployment/setup/aiews_setup.py init --repo <path>`。

## アップデート

既存のクローンから実行します（古いクローンは `ai-work-system` という名前かもしれません。GitHub が旧名をリダイレクトします）：

```text
git fetch --tags
git checkout v0.9.500
python -B deployment/setup/aiews_setup.py plan
# the wrapper keeps open Codex sessions working (it only runs the command if none is open); see INSTALL.md
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

0.9.203 からは、`apply` が Agent Memory を新しいホームに一度コピーし、古いプラグインを退役させます。
Codex では、名前が変わったフックを `/hooks` で信頼し、その後 `apply --agents codex --yes` をもう一度実行して
0.9.203 の Codex プラグインを退役させます。Orca では Codex ホームが 2 つあります（システムのものと Orca のもの）。
正確な順序は [INSTALL.md](INSTALL.md#what-install-does-manual-fallback) にあります。その後、古いセッションを再起動し、
`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py migrate --merge` を実行してください。

## 復旧とロールバック

- **Agent Memory を一時停止**：`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable`（`enable` で元に戻る）。
- **記憶の変更を取り消す**：`aiews_memory.py history` の後に `restore <id>`、または `~/.aiews/memory/backups/` にある
  自動スナップショットのいずれかを `import` します。
- **別のコンピューターへ移す**：`aiews_memory.py export --out <file>`、移行先で `import <file>`。
- **インストールを取り消す**：`python -B deployment/setup/aiews_setup.py rollback`（apply ごとに 1 回）。
- **0.9.203 に戻す**：すべての apply について、逆順に、すべて、`python -B deployment/setup/aiews_setup.py rollback --backup <id>` を実行し（Orca ホームの apply のロールバックは同じ `CODEX_HOME` で）、その後 `verify`。Setup は順序違いのロールバックを拒否し、次のバックアップとその `CODEX_HOME` を示す `NEXT` を表示します。v0.9.203 のチェックアウトから再インストールしても 0.9.300 は元に**戻りません**：そのインストーラーが管理するのは `aiws-local` だけなので、2 つのプラグインセットが両方有効なままになります。`~/.aiws` にある 0.9.203 のストアには手が加わっていません。0.9.300 で書かれた記憶を持ち帰るには、`aiews_memory.py export --out <file>` を実行してから `import --merge <file>` を実行します（ストアを置き換えてしまう単なる `import` は決して使わないでください）。`~/.aiws` を削除するかどうかはあなたの判断です。

詳細は[リリースノート](distribution/RELEASE-0.9.500.md)と [deployment/continuity](deployment/continuity/README.md) にあります。

## 私たちの働き方

> **Make it exist. Make it work. Make it better.**
>
> **Rigor, sin burocracia** · **Excelencia, sin perfección** · **Autonomía, sin irresponsabilidad**
>
> *官僚主義なき厳密さ · 完璧主義なき卓越 · 無責任なき自律*

## 制限事項

- **ガードはヒューリスティックで、サンドボックスではありません。** 既知のコマンドとその一般的な変形を止めますが、意図的なスクリプトは止めません。認証情報をエージェントの環境から外すのは Orca の役割です（要望 ORCA-1）。Windows ではシェルコマンドごとに約 200 ms かかります。
- **ライブ検証は部分的です。** ガードのカナリアは Claude Code、Antigravity、Codex（隔離されたホーム）でライブで確認しました。0.9.500 のクローズチェックとイベント記録はテストで証明されていますが、まだ各エージェントのライブセッションでは確認していません。
- **Agent Memory は実験的です。** エージェントが保存するかどうか、学びをどれだけ細かく分けるか、記憶を使うかどうかは
  モデル次第です。誤った forget は記録され元に戻せますが、誰かが restore するまでその記憶は見えなくなります。
  記憶はコンピューター間で同期されません：export と import を使ってください。プロジェクトごとのスコープは
  1 人のユーザーのための慣習であり、セキュリティ境界ではありません。
- **Smart Routing はヒューリスティックです。** 測定された最適性やコスト削減はありません。
- **Codex では、使う各 Codex ホームで `/hooks` の信頼が必要**で、`aiews-continuity` プラグインのファイルを変える
  AIEWS の更新のたびにもう一度必要です（0.9.500 も該当します。0.9.300 ではフック名が変わりました）。
- **動作を確認したのは Windows 11 のみです。** macOS と Linux のエージェントセッションは未確認です。
- Orca に関する内容は Orca 1.4.265 で確認したもので、Orca の更新で変わる可能性があります。正しい結果、
  完全な自律、測定されたコスト削減のいずれも約束しません：エージェントは間違うことがあり、AIE-WS は
  その作業を範囲の明確な、見える、検証できるものにします。

## リポジトリの中身

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence と Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[配布物](distribution/README.md) · [インストール手順書](INSTALL.md) · [リリースノート](distribution/RELEASE-0.9.500.md)

## クレジットとライセンス

- AIE-WS：[MIT License](LICENSE)。0.9.203 まではリポジトリとプラグインの名前は `ai-work-system` でしたが、
  0.9.300 で名前が変わります（[リリースノート](distribution/RELEASE-0.9.300.md)を参照）。
- 国旗アイコン：[lipis/flag-icons](https://github.com/lipis/flag-icons)、[MIT License](docs/flags/LICENSE)。
- Project Persistence は [Planning with Files](https://github.com/OthmanAdi/planning-with-files)（MIT）の
  アイデアを取り入れています。[deployment/continuity](deployment/continuity/README.md#provenance) を参照。
- Agent Memory は [Engram](https://github.com/Gentleman-Programming/engram)（MIT、SQLite + FTS5 を使った AI コーディングエージェント向けの永続メモリ）から着想を得ています。着想のみであり、AIEWS は Engram に依存せず、そのコードも含みません。
