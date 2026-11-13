# A.I.W.S.

**人が導き、AI が支える。**

AI と協働するためのポータブルな方法です。人が方向と判断権を持ち、エージェントがアイデアを範囲の明確な、検証可能な作業に変える手助けをします。

**大切な情報を増やし、ノイズを減らす。**

**まず形にする。動くようにする。さらに良くする。**

官僚的にならずに厳密に · 無責任にならずに自律的に · 完璧を求めすぎずに優れた成果を

[はじめ方](#はじめ方) · [安定版 v0.9.0](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.0) · [ドキュメント](#ドキュメント)

[<img src="assets/flags/gb.svg" alt="English" width="100">](README.md) · [<img src="assets/flags/py.svg" alt="Español" width="100">](README.es.md) · [<img src="assets/flags/de.svg" alt="Deutsch" width="100">](README.de.md) · [<img src="assets/flags/jp.svg" alt="日本語" width="100">](README.ja.md)

## 仕組み

**人**が目的と範囲を定め、重要な判断を行い、結果を受け入れます。

**AIWS Orchestration** は作業の具体化と調整を助け、根拠を確認し、直接作業することも委任することもできます。**AIWS Worker** は、範囲を定めたタスクの実行と結果の報告を行うエージェントを導きます。人が Worker と直接作業することもできます。**Skills** は作業の種類に応じた方法を提供します。任意の **DLC** は、人または Orchestration が特定のミッションのために選ぶ外部 Skill で、正式パッケージには含まれず、権限も追加しません。Orca は任意です。

![アーキテクチャ：人が Orchestration または Worker を指揮し、正式な Skills と任意の DLC が両方に方法を、任意の Environment Adapter が Worker に環境情報を提供します。](assets/aiws-architecture.svg)


## ミッションの流れ

エージェントは調整と直接作業を行うか、範囲を定めたタスクを委任できます。人が Worker と直接作業することもできます。

![ミッションの流れ：二つの経路が人から始まります。直接：Worker がタスクを実行し、結果と根拠を返します。調整：Orchestration が計画し、自ら作業するか Worker に委任し、根拠を検証します。どちらも Human Gate で終わります。](assets/mission-flow.svg)


## 専門分野

A.I.W.S. 0.9 には、互いを補う二つの三分野があります。

| データ | IT |
| --- | --- |
| データエンジニアリング：信頼できるデータパイプライン | [開発](skills/aiws-development/SKILL.md)（`aiws-development`）：ソフトウェアの作成とレビュー |
| データ分析：データの理解と伝達 | [インフラ](skills/aiws-infrastructure/SKILL.md)（`aiws-infrastructure`）：システム、運用、信頼性 |
| データサイエンス：統計、実験、予測モデル | [サイバーセキュリティ](skills/aiws-cybersecurity/SKILL.md)（`aiws-cybersecurity`）：防御と検証 |

そのほかに、データ辞書、プレゼンテーション設計、スキルエンジニアリングの専門分野があります。Orchestration も Skill であり、Worker の指示は別のものです。行動と成果の比較評価は未実施です。技術検証は行動上の優位性を証明しません。

## はじめ方

採用されたバージョンは **[v0.9.0](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.0)** です。Git、Python 3.9 以降、この非公開リポジトリへのアクセス権、設定済みの対応エージェントが必要です。

1. 安定版を取得します：`git clone --branch v0.9.0 https://github.com/icaceresc/ai-work-system.git`
2. クローンしたリポジトリをエージェントで開き、[v0.9.0 のインストールガイド](https://github.com/icaceresc/ai-work-system/blob/v0.9.0/INSTALL.md) に従って A.I.W.S. をインストールするよう依頼します。
3. 提示された計画を確認し、ガイドに従ってインストールと検証を行います。ChatGPT では手動アップロードが必要です。利用可能な機能はエージェントとその能力によって異なります。

クローンするだけでは AIWS はインストールされません。既存のインストールを更新する前に移行ガイドを確認してください。

## ドキュメント

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Skills](skills/) · [AIWS Worker](worker/aiws-worker.md) · [Environment Adapter の例](worker/environment_adapter.example.md) · [配布](distribution/README.md) · [ミッションの履歴と制約](project/plans/aiws-090-human-driven-evolution.md) · [MIT ライセンス](LICENSE)
