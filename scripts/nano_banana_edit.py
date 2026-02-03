#!/usr/bin/env python3
"""
Nano Banana (Gemini Image) 圖片編輯腳本
支援 Nano Banana Pro 和舊版 Nano Banana
使用 fal.ai API 進行圖片編輯
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import fal_client
import requests
from dotenv import load_dotenv

load_dotenv()


def upload_image(image_path: str) -> str:
    """上傳本地圖片到 fal.ai 並返回 URL"""
    with open(image_path, "rb") as f:
        data = f.read()
    url = fal_client.upload(data, content_type="image/png")
    return url


def save_image(url: str, output_path: str) -> None:
    """從 URL 下載圖片並儲存"""
    response = requests.get(url)
    response.raise_for_status()
    with open(output_path, "wb") as f:
        f.write(response.content)


def main():
    parser = argparse.ArgumentParser(description="Nano Banana 圖片編輯（支援 Pro 和 v1）")
    
    # 必要參數
    parser.add_argument("--prompt", required=True, help="編輯提示詞")
    parser.add_argument("--images", nargs="+", required=True, help="參考圖片路徑（可多張）")
    
    # 可選參數
    parser.add_argument("--num-images", type=int, default=1, help="生成數量（預設: 1）")
    parser.add_argument("--aspect-ratio", default="1:1",
                        choices=["auto", "21:9", "16:9", "3:2", "4:3", "5:4", "1:1", "4:5", "3:4", "2:3", "9:16"],
                        help="圖片比例（預設: 1:1）")
    parser.add_argument("--resolution", default="2K",
                        choices=["1K", "2K", "4K"],
                        help="解析度（預設: 2K）")
    parser.add_argument("--output-format", default="png",
                        choices=["png", "jpeg", "webp"],
                        help="輸出格式（預設: png）")
    parser.add_argument("--seed", type=int, help="隨機種子")
    parser.add_argument("--enable-web-search", action="store_true", help="啟用網路搜尋")
    parser.add_argument("--model", default="pro",
                        choices=["pro", "v1"],
                        help="模型版本：pro=Nano Banana Pro, v1=Nano Banana v1（預設: pro）")
    parser.add_argument("--task-name", default="nano_banana_edit", help="任務名稱")
    
    args = parser.parse_args()
    
    # 檢查 API Key
    if not os.getenv("FAL_KEY"):
        print("錯誤: 請設定 FAL_KEY 環境變數")
        sys.exit(1)
    
    # 根據模型版本選擇 API 端點
    model_endpoints = {
        "pro": "fal-ai/nano-banana-pro/edit",
        "v1": "fal-ai/nano-banana/edit"
    }
    model_endpoint = model_endpoints[args.model]
    model_name = "nano-banana-pro" if args.model == "pro" else "nano-banana"
    
    print(f"正在使用 Nano Banana {'Pro' if args.model == 'pro' else 'v1'} 編輯圖片...")
    print(f"提示詞: {args.prompt}")
    print(f"參考圖片數量: {len(args.images)}")
    print(f"解析度: {args.resolution}")
    print(f"比例: {args.aspect_ratio}")
    
    # 上傳圖片
    image_urls = []
    for img_path in args.images:
        if img_path.startswith("http"):
            image_urls.append(img_path)
        else:
            print(f"上傳圖片: {img_path}")
            url = upload_image(img_path)
            image_urls.append(url)
    
    # 建立請求參數
    input_params = {
        "prompt": args.prompt,
        "image_urls": image_urls,
        "num_images": args.num_images,
        "aspect_ratio": args.aspect_ratio,
        "resolution": args.resolution,
        "output_format": args.output_format,
    }
    
    if args.seed is not None:
        input_params["seed"] = args.seed
    
    if args.enable_web_search:
        input_params["enable_web_search"] = True
    
    # 呼叫 API
    result = fal_client.subscribe(
        model_endpoint,
        arguments=input_params,
        with_logs=True,
    )
    
    # 建立輸出目錄
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    task_dir = Path("artifacts") / f"{timestamp}-{args.task_name}"
    task_dir.mkdir(parents=True, exist_ok=True)
    
    # 儲存結果
    outputs = []
    for i, image in enumerate(result["images"], 1):
        filename = f"{i:02d}_nano_banana_edit.{args.output_format}"
        output_path = task_dir / filename
        save_image(image["url"], str(output_path))
        print(f"已儲存: {output_path}")
        
        outputs.append({
            "filename": filename,
            "model": model_name,
            "prompt": args.prompt,
            "parameters": {
                "aspect_ratio": args.aspect_ratio,
                "resolution": args.resolution,
                "seed": args.seed,
                "model_version": args.model
            }
        })
    
    # 儲存參數記錄
    params_record = {
        "task_name": args.task_name,
        "created_at": datetime.now().isoformat(),
        "outputs": outputs
    }
    
    params_path = task_dir / "params.json"
    with open(params_path, "w", encoding="utf-8") as f:
        json.dump(params_record, f, ensure_ascii=False, indent=2)
    print(f"參數記錄已儲存至: {params_path}")
    
    print(f"生成完成！結果儲存於: {task_dir}")


if __name__ == "__main__":
    main()
