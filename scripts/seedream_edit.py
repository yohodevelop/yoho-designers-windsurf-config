#!/usr/bin/env python3
"""
Seedream 4.5 Edit 腳本 - 使用 Seedream 4.5 編輯/重製圖片
支援多張參考圖片輸入，適合 banner 重製
"""

import argparse
import os
import sys
import json
import base64
from datetime import datetime
from pathlib import Path

import fal_client
import requests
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


def download_image(url: str, output_path: str) -> str:
    """下載圖片並儲存到指定路徑"""
    response = requests.get(url)
    response.raise_for_status()
    
    with open(output_path, 'wb') as f:
        f.write(response.content)
    
    return output_path


def generate_image(
    prompt: str,
    image_urls: list,
    width: int = None,
    height: int = None,
    image_size: str = None,
    num_images: int = 1,
    max_images: int = 1,
    seed: int = None,
    sync_mode: bool = False,
    enable_safety_checker: bool = True,
) -> dict:
    """使用 Seedream 4.5 Edit 生成圖片"""
    
    # 處理圖片 URL（上傳本地圖片）
    processed_urls = [upload_image(url) for url in image_urls]
    
    input_params = {
        "prompt": prompt,
        "image_urls": processed_urls,
        "num_images": num_images,
        "max_images": max_images,
        "enable_safety_checker": enable_safety_checker,
    }
    
    # 設定圖片尺寸
    if width and height:
        input_params["image_size"] = {"width": width, "height": height}
    elif image_size:
        input_params["image_size"] = image_size
    
    if seed is not None:
        input_params["seed"] = seed
    if sync_mode:
        input_params["sync_mode"] = sync_mode
    
    print(f"正在使用 Seedream 4.5 Edit 生成圖片...")
    print(f"提示詞: {prompt[:100]}..." if len(prompt) > 100 else f"提示詞: {prompt}")
    print(f"參考圖片數量: {len(processed_urls)}")
    if width and height:
        print(f"目標尺寸: {width}x{height}")
    elif image_size:
        print(f"目標尺寸: {image_size}")
    
    result = fal_client.subscribe(
        "fal-ai/bytedance/seedream/v4.5/edit",
        arguments=input_params,
    )
    
    return result


def save_output(
    result: dict,
    task_name: str,
    prompt: str,
    width: int,
    height: int,
    seed: int,
    output_dir: str = "artifacts",
) -> str:
    """儲存生成結果到 artifacts 目錄"""
    
    # 建立任務目錄
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    task_dir = os.path.join(output_dir, f"{timestamp}-{task_name}")
    os.makedirs(task_dir, exist_ok=True)
    
    images = result.get("images", [])
    saved_files = []
    
    for i, image in enumerate(images, 1):
        image_url = image.get("url")
        if image_url:
            filename = f"{i:02d}_seedream_edit.png"
            filepath = os.path.join(task_dir, filename)
            download_image(image_url, filepath)
            saved_files.append({
                "filename": filename,
                "model": "seedream-4.5-edit",
                "prompt": prompt,
                "parameters": {
                    "width": width,
                    "height": height,
                    "seed": seed,
                }
            })
            print(f"已儲存: {filepath}")
    
    # 儲存參數記錄
    params_file = os.path.join(task_dir, "params.json")
    params_data = {
        "task_name": task_name,
        "created_at": datetime.now().isoformat(),
        "outputs": saved_files,
    }
    with open(params_file, 'w', encoding='utf-8') as f:
        json.dump(params_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n參數記錄已儲存至: {params_file}")
    return task_dir


def main():
    parser = argparse.ArgumentParser(
        description="使用 Seedream 4.5 Edit 編輯/重製圖片"
    )
    
    # 必要參數
    parser.add_argument(
        "--prompt",
        type=str,
        required=True,
        help="編輯提示詞"
    )
    parser.add_argument(
        "--images",
        type=str,
        nargs="+",
        required=True,
        help="參考圖片路徑（本地檔案或 URL），最多 10 張"
    )
    
    # 尺寸參數
    parser.add_argument(
        "--width",
        type=int,
        default=None,
        help="輸出圖片寬度（512-2048）"
    )
    parser.add_argument(
        "--height",
        type=int,
        default=None,
        help="輸出圖片高度（512-2048）"
    )
    parser.add_argument(
        "--image-size",
        type=str,
        default=None,
        choices=[
            "square_hd",
            "square",
            "portrait_4_3",
            "portrait_16_9",
            "landscape_4_3",
            "landscape_16_9",
            "auto_2K",
            "auto_4K",
        ],
        help="預設圖片尺寸（與 width/height 二擇一）"
    )
    
    # 生成參數
    parser.add_argument(
        "--num-images",
        type=int,
        default=1,
        help="生成圖片數量（預設: 1）"
    )
    parser.add_argument(
        "--max-images",
        type=int,
        default=1,
        help="每次生成的最大圖片數（預設: 1）"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="隨機種子（用於重現結果）"
    )
    parser.add_argument(
        "--sync-mode",
        action="store_true",
        help="同步模式（返回 data URI）"
    )
    parser.add_argument(
        "--no-safety-checker",
        action="store_true",
        help="停用安全檢查器"
    )
    
    # 輸出參數
    parser.add_argument(
        "--task-name",
        type=str,
        default="seedream_edit",
        help="任務名稱（用於輸出目錄）"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="artifacts",
        help="輸出目錄（預設: artifacts）"
    )
    
    args = parser.parse_args()
    
    # 檢查 FAL_KEY
    if not os.getenv("FAL_KEY"):
        print("錯誤: 請設定 FAL_KEY 環境變數")
        sys.exit(1)
    
    # 檢查圖片數量
    if len(args.images) > 10:
        print("警告: 最多只能使用 10 張參考圖片，將只使用前 10 張")
        args.images = args.images[:10]
    
    # 檢查圖片是否存在
    for img in args.images:
        if not img.startswith(('http://', 'https://')) and not os.path.exists(img):
            print(f"錯誤: 找不到圖片檔案: {img}")
            sys.exit(1)
    
    # 檢查尺寸參數
    if args.width and args.height:
        if not (512 <= args.width <= 2048 and 512 <= args.height <= 2048):
            print("錯誤: 寬度和高度必須在 512-2048 之間")
            sys.exit(1)
    elif not args.image_size and not (args.width and args.height):
        print("警告: 未指定尺寸，將使用 auto_4K")
        args.image_size = "auto_4K"
    
    try:
        # 生成圖片
        result = generate_image(
            prompt=args.prompt,
            image_urls=args.images,
            width=args.width,
            height=args.height,
            image_size=args.image_size,
            num_images=args.num_images,
            max_images=args.max_images,
            seed=args.seed,
            sync_mode=args.sync_mode,
            enable_safety_checker=not args.no_safety_checker,
        )
        
        # 儲存結果
        task_dir = save_output(
            result=result,
            task_name=args.task_name,
            prompt=args.prompt,
            width=args.width,
            height=args.height,
            seed=args.seed,
            output_dir=args.output_dir,
        )
        
        print(f"\n生成完成！結果儲存於: {task_dir}")
        
    except Exception as e:
        print(f"錯誤: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
