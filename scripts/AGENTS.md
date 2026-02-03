# Python 腳本開發規範

此目錄存放所有調用 fal.ai API 的 Python 腳本。

## 命名規範

- 格式：`{provider}_{model}_{operation}.py`
- 範例：
  - `seedream_text2img.py`
  - `flux_img2img.py`
  - `kling_text2video.py`

## 開發規範

- 使用 `argparse` 處理命令列參數
- 所有 API 金鑰從 `.env` 讀取 `FAL_KEY`
- 使用 `python-dotenv` 套件
- 禁止將參數寫死在腳本中
- 建立新腳本前必須使用 `mcp0_SearchFal` 查詢 API 參數

## 執行環境

```bash
source /home/dev/projects/_default/.venv/bin/activate
python scripts/{script_name}.py --help
```

## 注意事項

- 每個腳本都要有對應的使用說明寫入根目錄 `AGENTS.md`
- 不同模型的參數名稱可能不同，務必查詢 API 文檔
