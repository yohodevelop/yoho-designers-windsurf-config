---
description: Banner 重製 Workflow  將中文產品 banner 重新生成為指定尺寸，保持畫面元素和文案。
auto_execution_mode: 3
---
# Banner 重製 Workflow

將中文產品 banner 重新生成為指定尺寸，保持畫面元素和文案。

## 快速開始（推薦）

使用批次生成腳本，一次處理多個尺寸：

```bash
python scripts/batch_remake_banner.py \
    --image <原始banner圖片> \
    --sizes 1920x1080 1080x1920 1600x1200 1200x1600 \
    --task-name <任務名稱>
```

此腳本會：
1. 使用 Vision LLM 分析原圖並為每個尺寸生成專屬佈局提示詞
2. 同時使用 Seedream 4.5 和 Nano Banana Pro 各生成 1 張
3. 所有結果存到同一個任務目錄，每張圖有獨立的參數記錄

## 詳細步驟（手動流程）

### 1. 分析原始 Banner（可選）

如需單獨分析 banner，使用：

```bash
python scripts/banner_analyze.py --image <banner圖片路徑> --width <目標寬度> --height <目標高度>
```

### 2. 批次重製 Banner

```bash
python scripts/batch_remake_banner.py \
    --image <原始banner圖片> \
    --sizes <尺寸1> <尺寸2> ... \
    --task-name <任務名稱>
```

參數說明：
- `--image`: 原始 banner 圖片路徑（必要）
- `--sizes`: 目標尺寸清單，格式 WIDTHxHEIGHT（必要）
- `--task-name`: 任務名稱（預設: banner_remake）
- `--vision-model`: Vision LLM 模型（預設: google/gemini-flash-1.5）
- `--nano-model`: Nano Banana 版本 pro/v1（預設: pro）
- `--resolution`: Nano Banana 解析度 1K/2K/4K（預設: 2K）
- `--skip-seedream`: 跳過 Seedream 生成
- `--skip-nano`: 跳過 Nano Banana 生成

### 3. 檢視生成結果

生成的圖片會儲存在單一任務目錄：

```
artifacts/{timestamp}-{task_name}/
├── 1920x1080_prompt.txt      # 該尺寸的佈局提示詞
├── 1920x1080_seedream.png    # Seedream 生成結果
├── 1920x1080_seedream_params.json
├── 1920x1080_nano.png        # Nano Banana 生成結果
├── 1920x1080_nano_params.json
├── 1080x1920_prompt.txt
├── 1080x1920_seedream.png
├── ...
└── params.json               # 總參數記錄
```

比較兩個模型的結果，選擇效果最好的版本。

## 提示詞技巧

### Seedream 4.5 海報製作最佳實踐

1. **明確指定參考圖**: 使用 "Figure 1", "Figure 2" 指代各參考圖
2. **保留文案**: 明確說明 "copy the text/title from Figure X"
3. **風格描述**: 加入 "commercial photography", "product advertisement", "marketing banner"
4. **構圖指示**: 使用 "composition", "layout", "positioning" 等詞彙
5. **品質關鍵詞**: "high quality", "professional", "clean design"

### 範例提示詞

```
Recreate the product banner from Figure 1 in a new aspect ratio. 
Keep all visual elements: the cheerful middle-aged man with raised fist, 
the product box on the left, water splash effects in the background.
Copy all Chinese text exactly as shown: brand logo "悠活原力" at top left,
main title "維護尊嚴", subtitle "收放自如", bottom tagline "鎖住緊要關頭 精準釋放".
Style: professional health supplement advertisement, clean modern design,
light blue gradient background with dynamic water elements.
```

## 注意事項

- Seedream 4.5 edit 端點尺寸限制: 512-2048 像素
- 最多支援 10 張參考圖
- 中文文案可能需要多次調整才能完美呈現
- 建議先用小尺寸測試，確認效果後再生成大尺寸

