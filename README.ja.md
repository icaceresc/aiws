# A.I.W.S. 0.9.201 — Project Persistence

**Human Driven. AI Powered.**

人が方向を決め、判断の権限を持ちます。エージェントはアイデアを、範囲と検証の根拠が明確な作業に変えます。AIWS は作業範囲、許可、検証、引き継ぎの共通手法を提供し、セッションごとに判断を再構築する負担を減らします。結果の正しさを保証するものではありません。

[English](README.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [日本語](README.ja.md)

## 2つの基本要素と4つの主要機能

1. **AIWS Orchestration** は目的を明確にし、作業を調整し、結果が目的を満たすか検証します。
2. **AIWS Worker Core** は許可された範囲で調査、実装、確認を行い、根拠を報告するための指針です。
3. **Intelligent Routing** は作業内容、利用可能な選択肢、リソースに応じて、直接実行か Workers への委任か、エージェント、モデル、推論の強度を選びます。要求した設定と実際に確認できた設定を区別します。
4. **Project & Scratch / Persistence** は目的、判断、進捗を `project/` に保存し、セッション間で引き継ぎます。一時的な実験は Git 管理対象外の `scratch/` に置きます。Git は変更を追跡し、レビュー可能にします。

Orchestration と Worker Core が2つの基本要素です。Routing と Persistence によって、複数の作業やセッションでも活用できます。専門 Skills は必要な技術手法を補い、新しい調整階層は追加しません。

```mermaid
flowchart LR
    H[Human] --> O[AIWS Orchestration]
    O --> W[Workers]
    W --> V[Verified results]
    V --> H
    R[Intelligent Routing] -.-> O
    P[Project Persistence] -.-> O
    P -.-> W
    S[Specialist Skills] -.-> W
```


人が作業範囲を許可し、結果を受け入れます。Orchestrator は直接実行するか、**Job Packet** を委任します。Job Packet は目的、背景、許可された変更、権限、受け入れ条件、報告内容を定めた作業契約です。

## エージェントと Orca

Codex、Claude Code、Antigravity、OpenCode は、それぞれの標準の指示と Skills の仕組みで調整役にも実行役にもなれます。Orca は作業環境、管理された Workers、実行の根拠を扱う任意のランタイムであり、5つ目のエージェントでも必須要件でもありません。ChatGPT は既存の AIWS Plugin でミッションの準備を支援できます。アカウントへの更新は ChatGPT 内で確認します。

## インストールと使い始め

Git、Python 3.9 以上、設定済みの対応エージェントが必要です。このリポジトリは現在、非公開アクセスを必要とします。[v0.9.201](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.201) から始めます。

```text
git clone --branch v0.9.201 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
```


エージェントに [INSTALL.md](INSTALL.md) に沿ったインストールまたは更新を依頼し、検出された計画を確認して適用し、新しいセッションで検証してください。クローンだけではインストールされません。作業時は目的と境界を伝え、委任が役立つ場合に Job Packet を使います。標準の認証と設定を維持し、インストーラーがバックアップとロールバックを提供します。

## 既知の制限

過去の総合実地テストの判定は **FAIL** のまま保存します。その後の承認済み修正を採用し、同テストは再実施していません。Routing は状況に依存するヒューリスティックであり、数学的に証明された最適化ではありません。信頼性向上、利用枠や費用の節約は測定していません。トレース検出器には誤検出と見逃しがあり、内容の意味を確認する必要があります。検出がないことは安全の証明ではありません。

[過去の FAIL](evals/four-pillars/jp092-fire-evidence/REPORT.md) · [検出器の指摘](evals/four-pillars/jp092-corrective/review-2.md) · [リリースとロールバック](distribution/RELEASE-0.9.201.md)

## 参照先

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) · [配布形式](distribution/README.md) · [MIT ライセンス](LICENSE)

**Make it exist. Make it work. Make it better.**
