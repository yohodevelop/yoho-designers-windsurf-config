# AI Designer 專案指令

這是一個透過 AI 產出圖片、聲音、影片等內容的專案。

## 專案結構

```
yoho-designer/
├── AGENTS.md           # 本檔案 - 全域指令
├── scripts/            # Python 腳本（調用 fal.ai API）
├── artifacts/          # 產出物（圖片、影片、聲音）
├── prompts/            # 提示詞儲存
├── references/         # 參考圖片
└── .env                # API 金鑰（FAL_KEY）
```

## 腳本使用說明

### 可用腳本

#### `banner_analyze.py` - Banner 分析
使用 Vision LLM 分析 banner 圖片，提取中文文案和畫面元素。

```bash
source .venv/bin/activate
python scripts/banner_analyze.py --image <圖片路徑> --width <目標寬度> --height <目標高度>
```

參數：
- `--image`: Banner 圖片路徑（必要）
- `--width`: 目標輸出寬度（必要）
- `--height`: 目標輸出高度（必要）
- `--model`: Vision 模型（預設: google/gemini-2.0-flash-001）
- `--output-dir`: 分析報告輸出目錄（預設: prompts）

---

#### `seedream_edit.py` - Seedream 4.5 圖片編輯
使用 Seedream 4.5 Edit 編輯/重製圖片，支援多張參考圖片。

```bash
source .venv/bin/activate
python scripts/seedream_edit.py --prompt "<提示詞>" --images <參考圖片> --width <寬度> --height <高度>
```

參數：
- `--prompt`: 編輯提示詞（必要）
- `--images`: 參考圖片路徑，最多 10 張（必要）
- `--width`: 輸出寬度 512-2048
- `--height`: 輸出高度 512-2048
- `--image-size`: 預設尺寸（與 width/height 二擇一）
- `--num-images`: 生成數量（預設: 1）
- `--seed`: 隨機種子
- `--task-name`: 任務名稱（預設: seedream_edit）

---

#### `seedream_text2img.py` - Seedream 4.5 文字生成圖片
使用 Seedream 4.5 從文字提示詞生成圖片。

```bash
source .venv/bin/activate
python scripts/seedream_text2img.py --prompt "<提示詞>" --width <寬度> --height <高度>
```

參數：
- `--prompt`: 生成提示詞（必要）
- `--negative-prompt`: 負面提示詞
- `--width`: 輸出寬度 512-2048
- `--height`: 輸出高度 512-2048
- `--image-size`: 預設尺寸（與 width/height 二擇一）
- `--num-images`: 生成數量（預設: 1）
- `--seed`: 隨機種子
- `--task-name`: 任務名稱（預設: seedream_t2i）

---

#### `download_image.py` - 下載圖片
從 URL 下載圖片到指定目錄。

```bash
source .venv/bin/activate
python scripts/download_image.py --url "<圖片URL>" --name <檔案描述>
```

參數：
- `--url`: 圖片 URL（必要）
- `--output`: 輸出檔案路徑
- `--output-dir`: 輸出目錄（預設: references）
- `--name`: 檔案名稱描述

---

#### `nano_banana_edit.py` - Nano Banana 圖片編輯
使用 Google Nano Banana 編輯圖片，支援 Pro 和 v1 版本，支援多張參考圖片，文字渲染能力較強。

```bash
source .venv/bin/activate
python scripts/nano_banana_edit.py --prompt "<提示詞>" --images <參考圖片> --resolution 2K
```

參數：
- `--prompt`: 編輯提示詞（必要）
- `--images`: 參考圖片路徑，可多張（必要）
- `--num-images`: 生成數量（預設: 1）
- `--aspect-ratio`: 圖片比例（預設: 1:1，可選: auto, 21:9, 16:9, 3:2, 4:3, 5:4, 1:1, 4:5, 3:4, 2:3, 9:16）
- `--resolution`: 解析度（預設: 2K，可選: 1K, 2K, 4K）
- `--output-format`: 輸出格式（預設: png）
- `--seed`: 隨機種子
- `--enable-web-search`: 啟用網路搜尋
- `--model`: 模型版本（預設: pro，可選: pro, v1）
  - `pro`: Nano Banana Pro（Gemini 3 Pro Image）
  - `v1`: Nano Banana v1（舊版）
- `--task-name`: 任務名稱（預設: nano_banana_edit）

---

#### `batch_remake_banner.py` - 批次 Banner 重製
批次重製 banner 到多個尺寸，整合 Vision LLM 佈局分析，同時使用 Seedream 4.5 和 Nano Banana Pro 生成。

```bash
source .venv/bin/activate
python scripts/batch_remake_banner.py --image <原始banner> --sizes 1920x1080 1080x1920 --task-name <任務名稱>
```

參數：
- `--image`: 原始 banner 圖片路徑（必要）
- `--sizes`: 目標尺寸清單，格式 WIDTHxHEIGHT（必要）
- `--task-name`: 任務名稱（預設: banner_remake）
- `--vision-model`: Vision LLM 模型（預設: google/gemini-flash-1.5）
- `--nano-model`: Nano Banana 版本（預設: pro，可選: pro, v1）
- `--resolution`: Nano Banana 解析度（預設: 2K，可選: 1K, 2K, 4K）
- `--skip-seedream`: 跳過 Seedream 生成
- `--skip-nano`: 跳過 Nano Banana 生成

輸出結構：
```
artifacts/{timestamp}-{task_name}/
├── 1920x1080_prompt.txt          # 佈局提示詞
├── 1920x1080_seedream.png        # Seedream 結果
├── 1920x1080_seedream_params.json
├── 1920x1080_nano.png            # Nano Banana 結果
├── 1920x1080_nano_params.json
└── params.json                   # 總參數記錄
```

---

*此檔案會隨著腳本的新增或修改而更新*
