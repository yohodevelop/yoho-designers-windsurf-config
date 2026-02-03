#!/usr/bin/env python3
"""
下載圖片到指定目錄
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import requests


def download_image(url: str, output_path: str) -> str:
    """下載圖片並儲存到指定路徑"""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, 'wb') as f:
        f.write(response.content)
    
    return output_path


def main():
    parser = argparse.ArgumentParser(description="下載圖片到指定目錄")
    parser.add_argument(
        "--url",
        type=str,
        required=True,
        help="圖片 URL"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="輸出檔案路徑（預設自動生成）"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="references",
        help="輸出目錄（預設: references）"
    )
    parser.add_argument(
        "--name",
        type=str,
        default=None,
        help="檔案名稱描述（用於自動命名）"
    )
    
    args = parser.parse_args()
    
    # 決定輸出路徑
    if args.output:
        output_path = args.output
    else:
        # 從 URL 取得副檔名
        parsed = urlparse(args.url)
        ext = Path(parsed.path).suffix or ".png"
        
        # 生成檔名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name = args.name or "image"
        filename = f"{timestamp}_{name}{ext}"
        output_path = os.path.join(args.output_dir, filename)
    
    try:
        result = download_image(args.url, output_path)
        print(f"已下載: {result}")
    except Exception as e:
        print(f"錯誤: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
