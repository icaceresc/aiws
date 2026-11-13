# A.I.W.S.

**人が導き、AI が支える。**

AI と協働するためのポータブルな方法です。人が方向と判断権を持ち、エージェントがアイデアを範囲の明確な、検証可能な作業に変える手助けをします。

**大切な情報を増やし、ノイズを減らす。**

**まず形にする。動くようにする。さらに良くする。**

官僚的にならずに厳密に · 無責任にならずに自律的に · 完璧を求めすぎずに優れた成果を

[はじめ方](#はじめ方) · [安定版 v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3) · [ドキュメント](#ドキュメント)

[<img src="assets/flags/gb.svg" alt="English" width="100">](README.md) · [<img src="assets/flags/py.svg" alt="Español" width="100">](README.es.md) · [<img src="assets/flags/de.svg" alt="Deutsch" width="100">](README.de.md) · [<img src="assets/flags/jp.svg" alt="日本語" width="100">](README.ja.md)

## 仕組み

**人**が目的と範囲を定め、重要な判断を行い、結果を受け入れます。

**AIWS Orchestration** は作業の具体化と調整を助け、根拠を確認し、直接作業することも委任することもできます。**AIWS Worker** は、範囲を定めたタスクの実行と結果の報告を行うエージェントを導きます。人が Worker と直接作業することもできます。**Skills** は作業の種類に応じた方法を提供します。Orca は任意です。

![アーキテクチャ：人が作業を主導し、Orchestration、Worker、Skills、任意の拡張が支えます。](assets/aiws-architecture.svg)

1 人 · 2 AIWS Orchestration · 3 Skills · 4 AIWS Worker · 5 任意の拡張 · 6 Environment Adapter

## ミッションの流れ

エージェントは調整と直接作業を行うか、範囲を定めたタスクを委任できます。人が Worker と直接作業することもできます。

![ミッションの流れ：人が目標を定め、Orchestration が委任または直接作業し、根拠を検証して結果を返します。人は Worker と直接作業することもできます。](assets/mission-flow.svg)

1 人 · 2 Orchestration · 3 Worker · 4 直接作業 · 5 Orchestration が検証

## 専門分野

0.9 候補版は、互いを補う二つの三分野を目指しています。

| データ | IT |
| --- | --- |
| データエンジニアリング：信頼できるデータパイプライン | [開発](skills/aiws-development/SKILL.md)（`aiws-development`）：ソフトウェアの作成とレビュー |
| データ分析：データの理解と伝達 | [インフラ](skills/aiws-infrastructure/SKILL.md)（`aiws-infrastructure`）：システム、運用、信頼性 |
| データサイエンス：統計、実験、予測モデル | [サイバーセキュリティ](skills/aiws-cybersecurity/SKILL.md)（`aiws-cybersecurity`）：防御と検証 |

そのほかに、データ辞書、プレゼンテーション設計、スキルエンジニアリングの専門分野があります。Orchestration も Skill であり、Worker の指示は別のものです。これらは候補版で目指す能力で、実装と検証は進行中です。このチェックアウトではデータサイエンスは `data-science` という名前です。安定版の名前と内容は異なります。

## はじめ方

公開済みの安定版は **[v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3)** です。Git、Python 3.9 以降、この非公開リポジトリへのアクセス権、設定済みの対応エージェントが必要です。

1. 安定版を取得します：`git clone --branch v0.8.3 https://github.com/icaceresc/ai-work-system.git`
2. クローンしたリポジトリをエージェントで開き、[v0.8.3 のインストールガイド](https://github.com/icaceresc/ai-work-system/blob/v0.8.3/INSTALL.md) に従って A.I.W.S. をインストールするよう依頼します。
3. 提示された計画を確認し、ガイドに従ってインストールと検証を行います。ChatGPT では手動アップロードが必要です。利用可能な機能はエージェントとその能力によって異なります。

クローンするだけでは AIWS はインストールされません。このページは未公開の 0.9 候補版を説明しており、v0.8.3 をインストールしても候補版はインストールされません。

## ドキュメント

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Skills](skills/) · [AIWS Worker](worker/aiws-worker.md) · [Environment Adapter の例](worker/environment_adapter.example.md) · [配布](distribution/README.md) · [候補版の計画と制約](project/plans/aiws-090-human-driven-evolution.md) · [MIT ライセンス](LICENSE)
