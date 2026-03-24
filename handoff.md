# 【引き継ぎ】リアルタイム双方向翻訳ツール
更新日：2026-03-25

---

## プロジェクト概要

・目的：会議中の日本語↔ベトナム語をリアルタイム翻訳し、外国人スタッフが会議内容を把握できるようにする
・戦略：社内ツールとして実績を作る → 外国人スタッフを雇用する他社にSaaS提供

---

## 技術構成

・音声認識：OpenAI Whisper API（whisper-1）— 言語自動検出付き
・翻訳：Claude API（claude-sonnet-4-6）
・バックエンド：Python（Flask）
・フロントエンド：HTML/CSS/JavaScript（シングルファイル）
・音量検出：Web Audio API（VAD — Voice Activity Detection）

---

## ファイル構成

場所：`C:\Users\Okada\Desktop\realtime_translator`

```
realtime_translator/
├── app.py              ← Flaskサーバー（Whisper文字起こし + Claude翻訳）
├── requirements.txt    ← flask, anthropic, openai
├── handoff.md          ← この引き継ぎファイル
└── templates/
    └── index.html      ← UI（マイク入力 + 音量検出 + 翻訳表示）
```

---

## 動作確認済み

・マイクからのリアルタイム音声取得
・音量検出（VAD）で発話時のみ録音→送信
・Whisper APIで日本語の文字起こし + 言語自動検出
・Claude APIで日本語→ベトナム語翻訳（逆方向も対応済み、未テスト）
・翻訳結果を日本語・ベトナム語の両方で画面表示
・言語に応じてカード色分け（赤＝日→越、緑＝越→日）

---

## 環境情報

・OS：Windows
・Python：3.13.12
・作業フォルダ：`C:\Users\Okada\Desktop\realtime_translator`

### APIキー（Windowsユーザー環境変数に登録済み）

・`ANTHROPIC_API_KEY` → 登録済み
・`OPENAI_API_KEY` → 登録済み

### ローカル起動方法

```powershell
cd C:\Users\Okada\Desktop\realtime_translator
$env:ANTHROPIC_API_KEY = [System.Environment]::GetEnvironmentVariable('ANTHROPIC_API_KEY', 'User')
$env:OPENAI_API_KEY = [System.Environment]::GetEnvironmentVariable('OPENAI_API_KEY', 'User')
python app.py
```

ブラウザ（Chrome推奨）で `http://localhost:5001` にアクセス

---

## コスト実績

・テストセッション（約15回の発話、約102秒）：約3円
・30分会議の想定コスト：約30円
・月20回会議の想定：約600〜1,200円/月

---

## 現状の課題・改善点

(1) 閾値（SPEECH_THRESHOLD=20）が環境依存 → UIスライダーで調整可能にする
(2) ベトナム語→日本語の逆方向が未テスト
(3) デバッグ用の音量メーターが残っている → 本番では非表示 or 整理
(4) Aqua Voice等の音声ソフトとの干渉に注意
(5) 「はい」「うーん」等の相槌も翻訳される → 短すぎる発話のフィルタリング

---

## 次回やること

### 優先度高
- 閾値をUIスライダーで調整可能にする
- ベトナム語→日本語の逆方向テスト
- デバッグUIの整理

### 優先度中
- ConoHaサーバーへのデプロイ（議事録アプリと同じ要領）
- 会社PCからブラウザでアクセスできる状態にする

### 将来の展開
- 口コミ返信AIツール（バイリンガル版）も同様のSaaS展開
- 議事録アプリとセットで「多言語業務支援ツール」パッケージ化
- 他言語対応（英語、中国語等）

---

## 関連プロジェクト

・議事録アプリ：`C:\Users\Okada\Desktop\claude_projects`
・口コミ返信ツール（JSX）：元は`braincopy/口コミ返信AI生成ツール.jsx`
