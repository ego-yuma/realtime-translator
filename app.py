"""
リアルタイム双方向翻訳ツール
日本語 ↔ ベトナム語 自動検出・翻訳
Whisper API（文字起こし＋言語検出）+ Claude API（翻訳）
"""

import os
import json
import tempfile
from flask import Flask, render_template, request, jsonify
from anthropic import Anthropic
import openai

app = Flask(__name__)

# APIクライアント初期化
anthropic_client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
openai_client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

TRANSLATE_PROMPT_JA_TO_VI = """日本語をベトナム語に翻訳してください。
・ビジネス会議の文脈で自然な翻訳
・口語的な表現（「えーと」「あのー」等）は省いて意味だけ訳す
・JSON形式で返す：{"translated": "ベトナム語翻訳", "cleaned": "整形した日本語"}
・「整形した日本語」はフィラー除去・文法修正した読みやすい日本語
・JSONのみ出力。前置きや説明は不要"""

TRANSLATE_PROMPT_VI_TO_JA = """Dịch tiếng Việt sang tiếng Nhật.
・ビジネス会議の文脈で自然な日本語に翻訳
・口語的な表現は省いて意味だけ訳す
・JSON形式で返す：{"translated": "日本語翻訳", "cleaned": "整形したベトナム語"}
・JSONのみ出力。前置きや説明は不要"""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/transcribe", methods=["POST"])
def transcribe():
    """音声ファイルを受け取り、Whisperで文字起こし→言語検出→翻訳"""

    if "audio" not in request.files:
        return jsonify({"error": "音声データがありません"}), 400

    audio_file = request.files["audio"]

    # 一時ファイルに保存
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
        audio_file.save(tmp.name)
        tmp_path = tmp.name

    try:
        # Whisper APIで文字起こし（言語自動検出）
        with open(tmp_path, "rb") as f:
            whisper_response = openai_client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
                response_format="verbose_json",
            )

        text = whisper_response.text.strip()
        detected_lang = whisper_response.language  # "japanese", "vietnamese" 等

        if not text:
            return jsonify({"error": "音声を認識できませんでした"}), 400

        # 言語に応じて翻訳方向を決定
        if detected_lang == "vietnamese":
            direction = "vi_to_ja"
            prompt = TRANSLATE_PROMPT_VI_TO_JA
            source_flag = "🇻🇳"
            target_flag = "🇯🇵"
        else:
            # 日本語 or その他 → ベトナム語に翻訳
            direction = "ja_to_vi"
            prompt = TRANSLATE_PROMPT_JA_TO_VI
            source_flag = "🇯🇵"
            target_flag = "🇻🇳"

        # Claude APIで翻訳
        response = anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": f"{prompt}\n\n【翻訳するテキスト】\n{text}",
                }
            ],
        )

        result_text = response.content[0].text.strip()

        # JSONパース（```json ... ```の除去も含む）
        import re
        cleaned = re.sub(r'^```(?:json)?\s*', '', result_text)
        cleaned = re.sub(r'\s*```$', '', cleaned)
        cleaned = cleaned.strip()

        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError:
            result = {"translated": cleaned, "cleaned": text}

        return jsonify({
            "original": text,
            "cleaned": result.get("cleaned", text),
            "translated": result.get("translated", ""),
            "detected_lang": detected_lang,
            "direction": direction,
            "source_flag": source_flag,
            "target_flag": target_flag,
        })

    except Exception as e:
        print(f"エラー: {e}")
        return jsonify({"error": f"処理エラー: {str(e)}"}), 500

    finally:
        # 一時ファイル削除
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    print(f"双方向リアルタイム翻訳ツール起動中... http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)
