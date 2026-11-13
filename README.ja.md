# A.I.W.S.

**人が導き、AI が支える。**

A.I.W.S. は、AI と協働するためのポータブルな方法論です。人が方向と最終的な判断権を持ち、エージェントが意図を範囲の明確な検証可能な作業に変えます。

[はじめ方](#はじめ方) · [最新の安定版](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3) · [ドキュメント](#ドキュメント)

[<img src="assets/flags/gb.svg" alt="" width="18" height="9"> EN](README.md) · [<img src="assets/flags/py.svg" alt="" width="18" height="9"> ES](README.es.md) · [<img src="assets/flags/de.svg" alt="" width="18" height="9"> DE](README.de.md) · <img src="assets/flags/jp.svg" alt="" width="18" height="9"> JP

## 仕組み

Human が目的を定め、重要な意思決定を行います。AIWS Orchestration はミッションを調整し、範囲を定めた作業を Workers に委任できます。Canonical Skills は共通の専門知識を提供し、DLC は任意です。Worker Core と Environment Adapter が実行を導きます。これらは相補的な要素であり、必須の実行順序ではありません。

![A.I.W.S. のアーキテクチャ](assets/aiws-architecture.svg)

## ミッションの流れ

一つのエージェントが Orchestrator の役割を兼ね、直接作業することも委任することもできます。Human は重要な意思決定のために結果と根拠を受け取ります。Orca は任意です。

![A.I.W.S. のミッションの流れ](assets/mission-flow.svg)

図は英語です。編集可能な Mermaid ソースは[英語の README](README.md) にあります。

## はじめ方

安定版は **[v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3)** です。

1. 安定版を取得します：`git clone --branch v0.8.3 https://github.com/icaceresc/ai-work-system.git`。
2. 対応するエージェントでリポジトリを開きます。
3. [v0.8.3 の INSTALL.md](https://github.com/icaceresc/ai-work-system/blob/v0.8.3/INSTALL.md) に従い、記載された方法でインストールを検証します。

Git、Python 3.9 以降、この非公開リポジトリへのアクセス権、設定済みの対応エージェントが必要です。

## ドキュメント

[方法論とアーキテクチャ](skills/ai-work-system-orchestrator/SKILL.md) · [Canonical Skills](skills/) · [Worker Core](worker/worker_core.md) · [Environment Adapter](worker/environment_adapter.example.md) · [配布](distribution/README.md) · [根拠と制約](project/plans/aiws-084-core-evolution.md)

**ノイズを減らし、重要な情報を。** まず形にする。動くようにする。さらに良くする。
