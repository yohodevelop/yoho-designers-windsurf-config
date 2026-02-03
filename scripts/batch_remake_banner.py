#!/usr/bin/env python3
"""
批次 Banner 重製腳本
整合 Vision LLM 佈局分析和多尺寸批次生成
支援 Seedream 4.5 和 Nano Banana Pro 同時生成
"""

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import fal_client
import requests
from dotenv import load_dotenv

load_dotenv()

# 預設尺寸對應的 aspect ratio（給 Nano Banana Pro 用）
ASPECT_RATIOS = {
    "1920x1080": "16:9",
    "1080x1920": "9:16",
    "1600x1200": "4:3",
    "1200x1600": "3:4",
    "1280x1280": "1:1",
    "1200x628": "16:9",
    "628x1200": "9:16",
}

# Vision LLM 佈局分析的 System Prompt
LAYOUT_SYSTEM_PROMPT = """你是一位專業的廣告設計師，專門分析和重製產品 banner。

你的任務是：
1. 分析原始 banner 的視覺元素（人物、產品、背景、文字位置）
2. 根據目標尺寸，設計最佳的佈局方案
3. 生成詳細的英文提示詞，用於 AI 圖像生成

## 佈局原則

### 橫式 Banner（如 1920x1080, 16:9）
- 左右並排佈局
- 產品放左側或右側
- 人物放另一側
- 主標題放上方中央或產品上方
- 副標題和 slogan 放下方

### 直式 Banner（如 1080x1920, 9:16）
- 上下堆疊佈局
- 主標題放最上方
- 人物放中間
- 產品放下方
- slogan 放底部

### 方形 Banner（如 1280x1280, 1:1）
- 中心對稱佈局
- 人物和產品可對角放置
- 文字環繞中心

## 輸出格式

請直接輸出英文提示詞，格式如下：

```
Recreate this [產品類型] banner in [尺寸] format with [佈局描述].

Layout: [詳細佈局說明]

Visual elements:
- [元素1描述和位置]
- [元素2描述和位置]
- ...

Text elements (copy exactly):
- [文字1]: "[內容]" at [位置]
- [文字2]: "[內容]" at [位置]
- ...

Style: [風格描述]
```

注意：
1. 中文文字必須完整保留，用引號標示
2. 佈局描述要具體，說明每個元素的位置
3. 風格描述要專業，適合商業廣告
"""


def upload_image(image_path: str) -> str:
    """上傳本地圖片到 fal.ai 並返回 URL"""
    # 自動偵測 MIME 類型
    content_type = "image/png"  # 預設值
    if image_path.lower().endswith(".avif"):
        content_type = "image/avif"
    elif image_path.lower().endswith(".jpg") or image_path.lower().endswith(".jpeg"):
        content_type = "image/jpeg"
    elif image_path.lower().endswith(".webp"):
        content_type = "image/webp"
    
    with open(image_path, "rb") as f:
        data = f.read()
    url = fal_client.upload(data, content_type=content_type)
    return url


def save_image(url: str, output_path: str) -> None:
    """從 URL 下載圖片並儲存"""
    response = requests.get(url)
    response.raise_for_status()
    with open(output_path, "wb") as f:
        f.write(response.content)


def analyze_and_generate_prompt(image_url: str, target_size: str, vision_model: str) -> str:
    """使用 Vision LLM 分析圖片並生成該尺寸的佈局提示詞"""
    width, height = target_size.split("x")
    
    if int(width) > int(height):
        orientation = "horizontal/landscape"
    elif int(width) < int(height):
        orientation = "vertical/portrait"
    else:
        orientation = "square"
    
    user_prompt = f"""請分析這張 banner 圖片，並為目標尺寸 {target_size} ({orientation}) 生成最佳佈局的英文提示詞。

目標尺寸：{width} x {height} 像素
方向：{orientation}

請仔細分析圖片中的：
1. 所有中文文字（品牌名、標題、副標題、slogan）
2. 人物特徵和姿態
3. 產品包裝外觀
4. 背景元素（水花、漸層等）

然後根據 {orientation} 的佈局原則，生成適合這個尺寸的提示詞。"""

    result = fal_client.subscribe(
        "fal-ai/any-llm/vision",
        arguments={
            "model": vision_model,
            "prompt": user_prompt,
            "system_prompt": LAYOUT_SYSTEM_PROMPT,
            "image_url": image_url,
        },
    )
    
    return result.get("output", "")


def generate_with_seedream(prompt: str, image_url: str, width: int, height: int) -> dict:
    """使用 Seedream 4.5 生成圖片"""
    result = fal_client.subscribe(
        "fal-ai/bytedance/seedream/v4.5/edit",
        arguments={
            "prompt": prompt,
            "image_urls": [image_url],
            "image_size": {"width": width, "height": height},
            "num_images": 1,
            "max_images": 1,
            "enable_safety_checker": True,
        },
        with_logs=True,
    )
    return result


def generate_with_nano_banana(prompt: str, image_url: str, aspect_ratio: str, resolution: str, model_version: str) -> dict:
    """使用 Nano Banana 生成圖片"""
    endpoint = "fal-ai/nano-banana-pro/edit" if model_version == "pro" else "fal-ai/nano-banana/edit"
    
    result = fal_client.subscribe(
        endpoint,
        arguments={
            "prompt": prompt,
            "image_urls": [image_url],
            "aspect_ratio": aspect_ratio,
            "resolution": resolution,
            "num_images": 1,
            "output_format": "png",
        },
        with_logs=True,
    )
    return result


def process_single_size(size: str, image_url: str, task_dir: Path, args) -> dict:
    """處理單一尺寸的生成任務"""
    print(f"{'='*60}")
    print(f"處理尺寸: {size}")
    print(f"{'='*60}")
    
    # 解析尺寸
    try:
        width, height = map(int, size.split("x"))
    except ValueError:
        print(f"錯誤: 無效的尺寸格式 '{size}'，應為 WIDTHxHEIGHT")
        return None
    
    # 取得 aspect ratio
    aspect_ratio = ASPECT_RATIOS.get(size, "auto")
    
    # 使用 Vision LLM 生成佈局提示詞
    print(f"使用 {args.vision_model} 分析佈局...")
    try:
        layout_prompt = analyze_and_generate_prompt(image_url, size, args.vision_model)
        print(f"佈局提示詞已生成（{len(layout_prompt)} 字元）")
    except Exception as e:
        print(f"警告: Vision LLM 分析失敗: {e}")
        layout_prompt = f"Recreate this banner in {size} format. Keep all visual elements and Chinese text exactly as shown."
    
    # 儲存提示詞
    prompt_file = task_dir / f"{size}_prompt.txt"
    with open(prompt_file, "w", encoding="utf-8") as f:
        f.write(layout_prompt)
    print(f"提示詞已儲存: {prompt_file}")
    
    outputs = []
    
    # 使用 Seedream 生成
    if not args.skip_seedream:
        print(f"使用 Seedream 4.5 生成 {size}...")
        try:
            seedream_result = generate_with_seedream(layout_prompt, image_url, width, height)
            seedream_file = task_dir / f"{size}_seedream.png"
            save_image(seedream_result["images"][0]["url"], str(seedream_file))
            print(f"已儲存: {seedream_file}")
            
            # 儲存參數
            seedream_params = {
                "filename": f"{size}_seedream.png",
                "model": "seedream-4.5",
                "size": size,
                "width": width,
                "height": height,
                "prompt": layout_prompt,
            }
            seedream_params_file = task_dir / f"{size}_seedream_params.json"
            with open(seedream_params_file, "w", encoding="utf-8") as f:
                json.dump(seedream_params, f, ensure_ascii=False, indent=2)
            
            outputs.append(seedream_params)
        except Exception as e:
            print(f"錯誤: Seedream 生成失敗: {e}")
    
    # 使用 Nano Banana 生成
    if not args.skip_nano:
        model_name = f"nano-banana-{args.nano_model}"
        print(f"使用 Nano Banana {args.nano_model.upper()} 生成 {size}...")
        try:
            nano_result = generate_with_nano_banana(
                layout_prompt, image_url, aspect_ratio, args.resolution, args.nano_model
            )
            nano_file = task_dir / f"{size}_nano.png"
            save_image(nano_result["images"][0]["url"], str(nano_file))
            print(f"已儲存: {nano_file}")
            
            # 儲存參數
            nano_params = {
                "filename": f"{size}_nano.png",
                "model": model_name,
                "size": size,
                "aspect_ratio": aspect_ratio,
                "resolution": args.resolution,
                "prompt": layout_prompt,
            }
            nano_params_file = task_dir / f"{size}_nano_params.json"
            with open(nano_params_file, "w", encoding="utf-8") as f:
                json.dump(nano_params, f, ensure_ascii=False, indent=2)
            
            outputs.append(nano_params)
        except Exception as e:
            print(f"錯誤: Nano Banana 生成失敗: {e}")
    
    print()
    return {"size": size, "outputs": outputs}


def main():
    parser = argparse.ArgumentParser(
        description="批次 Banner 重製腳本",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
範例：
  # 生成多個尺寸
  python scripts/batch_remake_banner.py --image banner.png --sizes 1920x1080 1080x1920 1600x1200

  # 指定任務名稱
  python scripts/batch_remake_banner.py --image banner.png --sizes 1920x1080 --task-name yoho_banner

  # 使用不同的 Vision LLM
  python scripts/batch_remake_banner.py --image banner.png --sizes 1920x1080 --vision-model google/gemini-pro-1.5
        """
    )
    
    # 必要參數
    parser.add_argument("--image", required=True, help="原始 banner 圖片路徑")
    parser.add_argument("--sizes", nargs="+", required=True,
                        help="目標尺寸清單，格式：WIDTHxHEIGHT（如 1920x1080 1080x1920）")
    
    # 可選參數
    parser.add_argument("--task-name", default="banner_remake", help="任務名稱（預設: banner_remake）")
    parser.add_argument("--vision-model", default="google/gemini-2.0-flash-001",
                        help="Vision LLM 模型（預設: google/gemini-2.0-flash-001）")
    parser.add_argument("--nano-model", default="pro", choices=["pro", "v1"],
                        help="Nano Banana 版本（預設: pro）")
    parser.add_argument("--resolution", default="2K", choices=["1K", "2K", "4K"],
                        help="Nano Banana 解析度（預設: 2K）")
    parser.add_argument("--skip-seedream", action="store_true", help="跳過 Seedream 生成")
    parser.add_argument("--skip-nano", action="store_true", help="跳過 Nano Banana 生成")
    parser.add_argument("--max-workers", type=int, default=3,
                        help="最大併發數量（預設: 3）")
    
    args = parser.parse_args()
    
    # 檢查 API Key
    if not os.getenv("FAL_KEY"):
        print("錯誤: 請設定 FAL_KEY 環境變數")
        sys.exit(1)
    
    # 建立任務目錄
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    task_dir = Path("artifacts") / f"{timestamp}-{args.task_name}"
    task_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"任務目錄: {task_dir}")
    print(f"原始圖片: {args.image}")
    print(f"目標尺寸: {', '.join(args.sizes)}")
    print(f"Vision LLM: {args.vision_model}")
    print()
    
    # 上傳原始圖片
    print("上傳原始圖片...")
    if args.image.startswith("http"):
        image_url = args.image
    else:
        image_url = upload_image(args.image)
    print(f"圖片 URL: {image_url}")
    print(f"併發數量: {args.max_workers}")
    print()
    
    # 使用 ThreadPoolExecutor 併發處理多個尺寸
    all_outputs = []
    
    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        # 提交所有任務
        future_to_size = {
            executor.submit(process_single_size, size, image_url, task_dir, args): size
            for size in args.sizes
        }
        
        # 收集完成的結果
        for future in as_completed(future_to_size):
            size = future_to_size[future]
            try:
                result = future.result()
                if result and result.get("outputs"):
                    all_outputs.extend(result["outputs"])
            except Exception as e:
                print(f"錯誤: 處理尺寸 {size} 時發生異常: {e}")
    
    # 儲存總參數記錄
    summary = {
        "task_name": args.task_name,
        "created_at": datetime.now().isoformat(),
        "source_image": args.image,
        "vision_model": args.vision_model,
        "sizes": args.sizes,
        "outputs": all_outputs,
    }
    
    summary_file = task_dir / "params.json"
    with open(summary_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"{'='*60}")
    print(f"批次生成完成！")
    print(f"任務目錄: {task_dir}")
    print(f"總共生成: {len(all_outputs)} 張圖片")
    print(f"參數記錄: {summary_file}")


if __name__ == "__main__":
    main()
