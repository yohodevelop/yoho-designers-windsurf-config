#!/usr/bin/env python3
"""
將 base64 編碼的圖片儲存為檔案
"""

import argparse
import base64
import os
import sys
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description="儲存 base64 圖片")
    parser.add_argument("--base64", type=str, required=True, help="Base64 編碼的圖片資料")
    parser.add_argument("--output", type=str, required=True, help="輸出檔案路徑")
    
    args = parser.parse_args()
    
    # 移除可能的 data URI 前綴
    data = args.base64
    if data.startswith("data:"):
        data = data.split(",", 1)[1]
    
    # 解碼並儲存
    image_data = base64.b64decode(data)
    
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "wb") as f:
        f.write(image_data)
    
    print(f"已儲存: {args.output}")


if __name__ == "__main__":
    main()
