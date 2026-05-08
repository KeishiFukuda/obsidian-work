---
title: Claude Opus 4.7 — リーク情報と競合分析
created: 2026-04-06
modified: 2026-04-09
status: 未検討
category: 思想
tags:
  - AI
  - Anthropic
  - Claude
  - tech
source: https://www.youtube.com/watch?v=RNkQS0SLvj4
related:
  - "[[90.Archive/Dev report/MCP-Security-Design-Notes]]"
---

# Claude Opus 4.7 — リーク情報と競合分析

## 概要
Anthropicの次期モデル「Claude Opus 4.7」（コードネーム：Capybara / Mythos）に関するリーク情報と競合分析をまとめた動画（bitbiased.ai）の要点整理。Opus 4.6 の上位ティアとして2026年中盤〜後半に登場見込み。コーディング・推論で大幅な性能向上が示唆されている。

## 詳細
### リリースタイムライン
- Opus 4.5（2025年11月）→ Opus 4.6（2026年2月）の3〜4ヶ月サイクルから、2026年中盤〜後半に登場見込み
- リーク文書では Opus の「上位ティア」と位置付け — 単なるアップデートではなく新しい能力階層
- Anthropic CEO が「推論とコーディングに意味ある進歩」を公式に確認済み

### 性能・アーキテクチャ
- 100万トークンのコンテキストウィンドウを維持（GPT-4.1、Gemini 3 と同等）
- Dense decoder transformer アーキテクチャ（MoE ではない）
- SWE-bench: Opus 4.6 が 65.4%（GPT-4.1 は 54.6%）、Opus 4.7 はさらに「大幅に」上回ると記載
- パラメータ数は数千億規模以上と推定、Capybara はさらに大規模化

### 競合比較
- **GPT-4.1** — コーディング＋エコシステム（ChatGPT の消費者基盤、API 普及）
- **Gemini 3** — マルチモーダル（動画・音声・空間推論で優位、LM Arena 1501 ELO）
- **Llama 3（405B）** — オープンソース（セルフホスト・ファインチューニング可能）
- **Claude** — 純粋な推論力とコーディング深度で差別化

### 安全性（ASL-3）
- バイオセキュリティ・サイバーセキュリティの専門レッドチーム評価を実施
- Opus 4.6 でバイオセキュリティタスクのユーザー性能向上を確認 → 慎重な監視対象
- セキュリティチームに先行アクセスを提供してからの一般公開

### エンタープライズ・開発者向け
- AWS Bedrock / Google Vertex / Azure AI Foundry で提供
- リークで「Chyros」「Autodream」（高度なエージェント機能・永続メモリ）への言及
- コーディネーターモードによるタスク委任の仕組みも示唆

### AGI への距離感
- entry-level AI researcher の代替テスト → まだ不可
- ただし規模拡大に伴い「質的に新しい能力（emergent capabilities）」が現れる可能性
- 「自律型 AGI ではなく強力なツール」という慎重な立場

## 関連する考え
- Opus の「上位ティア」は能力の質的変化を意味するのか、量的拡大に過ぎないのか
- Emergent capabilities の議論 — どこまでが「創発」でどこからが「学習の延長」か
- AI 安全性のアプローチ比較（Anthropic ASL-3 vs OpenAI の安全評価）

## ステータス推移
- **2026-04-06**: 初案作成
- **2026-04-09**: YouTube 動画の要点を整理・記入
