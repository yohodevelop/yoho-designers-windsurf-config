#!/usr/bin/env python3
"""
Banner 分析腳本 - 使用 Vision LLM 分析 banner 圖片
提取中文文案和畫面元素，生成重製用的提示詞
"""

import argparse
import os
import sys
import json
import base64
from datetime import datetime
from pathlib import Path

import fal_client
from dotenv import load_dotenv

load_dotenv()


def upload_image(image_path: str) -> str:
    """上傳本地圖片到 fal storage 並返回 URL"""
    if image_path.startswith(('http://', 'https://')):
        return image_path
    
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # 使用 base64 data URI
    ext = Path(image_path).suffix.lower()
    mime_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.gif': 'image/gif',
        '.webp': 'image/webp',
    }
    mime_type = mime_types.get(ext, 'image/png')
    base64_data = base64.b64encode(image_data).decode('utf-8')
    return f"data:{mime_type};base64,{base64_data}"


def analyze_banner(
    image_path: str,
    width: int,
    height: int,
    model: str = "google/gemini-2.0-flash-001",
    system_prompt: str = None,
    temperature: float = None,
    max_tokens: int = None,
) -> dict:
    """使用 Vision LLM 分析 banner 圖片"""
    
    image_url = upload_image(image_path)
    
    if system_prompt is None:
        system_prompt = """你是一位專業的視覺設計分析師，專門分析產品廣告 banner。
請仔細分析圖片中的所有元素，並提供詳細的分析報告。
回覆請使用繁體中文，但提示詞部分請使用英文。"""

    prompt = f"""請分析這張產品 banner 圖片，我需要將它重製為 {width}x{height} 的尺寸。

請提供以下資訊：

## 1. 中文文案提取
請列出圖片中所有的中文文字，包括：
- 品牌名稱/Logo 文字
- 主標題
- 副標題
- 產品名稱
- 其他文案（如標語、說明文字等）

## 2. 畫面元素描述
請描述圖片中的主要視覺元素：
- 人物（如有）：外觀、表情、動作、服裝
- 產品：外觀、位置、特徵
- 背景：顏色、風格、特效
- 其他裝飾元素

## 3. 設計風格分析
- 整體色調
- 設計風格
- 排版特點

## 4. 英文提示詞（用於 AI 圖像生成）
請根據以上分析，生成一段詳細的英文提示詞，用於使用 Seedream 4.5 重製這張 banner。
提示詞應該：
- 描述所有視覺元素的位置和特徵
- 包含風格和氛圍描述
- 明確指出需要保留的中文文字（使用 "Chinese text: ..." 格式）
- 適合 {width}x{height} 的輸出尺寸
"""

    input_params = {
        "prompt": prompt,
        "system_prompt": system_prompt,
        "model": model,
        "image_urls": [image_url],
        "priority": "latency",
    }
    
    if temperature is not None:
        input_params["temperature"] = temperature
    if max_tokens is not None:
        input_params["max_tokens"] = max_tokens

    print(f"正在使用 {model} 分析圖片...")
    
    result = fal_client.subscribe(
        "fal-ai/any-llm/vision",
        arguments=input_params,
    )
    
    return result


def save_analysis_report(
    analysis_result: dict,
    image_path: str,
    width: int,
    height: int,
    output_dir: str = "prompts",
) -> str:
    """儲存分析報告到 prompts 目錄"""
    
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_name = Path(image_path).stem
    filename = f"{timestamp}_{image_name}_analysis.md"
    filepath = os.path.join(output_dir, filename)
    
    content = f"""# Banner 分析報告

**原始圖片**: {image_path}
**目標尺寸**: {width}x{height}
**分析時間**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

{analysis_result.get('output', '分析失敗')}
"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\n分析報告已儲存至: {filepath}")
    return filepath


def main():
    parser = argparse.ArgumentParser(
        description="使用 Vision LLM 分析 banner 圖片，提取文案和元素"
    )
    
    # 必要參數
    parser.add_argument(
        "--image",
        type=str,
        required=True,
        help="Banner 圖片路徑（本地檔案或 URL）"
    )
    parser.add_argument(
        "--width",
        type=int,
        required=True,
        help="目標輸出寬度"
    )
    parser.add_argument(
        "--height",
        type=int,
        required=True,
        help="目標輸出高度"
    )
    
    # 可選參數
    parser.add_argument(
        "--model",
        type=str,
        default="google/gemini-2.0-flash-001",
        choices=[
            "anthropic/claude-sonnet-4.5",
            "anthropic/claude-haiku-4.5",
            "anthropic/claude-3.7-sonnet",
            "anthropic/claude-3.5-sonnet",
            "anthropic/claude-3-haiku",
            "google/gemini-pro-1.5",
            "google/gemini-flash-1.5",
            "google/gemini-flash-1.5-8b",
            "google/gemini-2.0-flash-001",
            "google/gemini-2.5-flash",
            "google/gemini-2.5-flash-lite",
            "google/gemini-2.5-pro",
            "openai/gpt-4o",
            "openai/gpt-4.1",
            "openai/gpt-5-chat",
            "openai/gpt-5-mini",
            "meta-llama/llama-3.2-90b-vision-instruct",
            "meta-llama/llama-4-maverick",
            "meta-llama/llama-4-scout",
            "qwen/qwen3-vl-235b-a22b-instruct",
            "qwen/qwen3-vl-30b-a3b-instruct",
            "qwen/qwen3-vl-32b-instruct",
            "x-ai/grok-4-fast",
        ],
        help="Vision 模型（預設: google/gemini-2.0-flash-001）"
    )
    parser.add_argument(
        "--system-prompt",
        type=str,
        default=None,
        help="自訂系統提示詞"
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="生成溫度（0-2，越高越有創意）"
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="最大輸出 token 數"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="prompts",
        help="分析報告輸出目錄（預設: prompts）"
    )
    
    args = parser.parse_args()
    
    # 檢查 FAL_KEY
    if not os.getenv("FAL_KEY"):
        print("錯誤: 請設定 FAL_KEY 環境變數")
        sys.exit(1)
    
    # 檢查圖片是否存在
    if not args.image.startswith(('http://', 'https://')) and not os.path.exists(args.image):
        print(f"錯誤: 找不到圖片檔案: {args.image}")
        sys.exit(1)
    
    try:
        # 分析圖片
        result = analyze_banner(
            image_path=args.image,
            width=args.width,
            height=args.height,
            model=args.model,
            system_prompt=args.system_prompt,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
        )
        
        # 儲存報告
        report_path = save_analysis_report(
            analysis_result=result,
            image_path=args.image,
            width=args.width,
            height=args.height,
            output_dir=args.output_dir,
        )
        
        # 輸出分析結果
        print("\n" + "=" * 60)
        print("分析結果:")
        print("=" * 60)
        print(result.get('output', '分析失敗'))
        
    except Exception as e:
        print(f"錯誤: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
