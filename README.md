# 免觸碰智慧倒水機（ESP32 + MQTT + Node-RED）

**學生：** D1478228　陳振康（Tran Chan Khang）　班級：人工智慧一　逢甲大學　基礎程式設計(一) 115-1　授課老師：周永振

**GitHub 儲存庫（公開）：** <https://github.com/ckkang3011/115-1_FinalProject_D1478228_TranChanKhang>

把杯子放在超音波感測器下方，機器就會自動倒水幾秒後停止，不需要用手碰任何按鈕。
ESP32 會把杯數、溫度、濕度透過 MQTT 傳出；Node-RED 在儀表板顯示，並可從儀表板把指令傳回機器。

## 1. 情境與使用者故事（User Story）

> 身為**需要保持雙手乾淨的飲水機使用者（手濕、手髒或雙手正忙）**，我想要
> **把杯子放下水就自動流出並自動停止，同時能遠端看到已經倒了幾杯、機器是否還在運作**，
> 因為**碰觸共用的水龍頭或按鈕既不衛生，忘記關閉也容易讓水溢出來**。

MVP（最小可行產品）：有杯子就自動倒水、杯子被拿走就立刻停止、把狀態與杯數傳到儀表板。
留待之後：依實際水位停止、缺水警示、依日期的歷史統計。原因：超音波感測器裝在上方，只看得到杯口，看不到水位。
硬體與 GPIO 維持不變，也不再增加新功能，專心把現有功能做穩（每種異常都有處理）。

### 實作計畫與進度（Q2）

**資料流程：誰量測 → 誰傳送 → 誰接收 → 誰判斷 → 誰顯示 → 存在哪裡**

| 步驟 | 負責者 | 做什麼 |
|---|---|---|
| 量測 | HC-SR04、DHT11（由 ESP32 讀取） | 距離（有沒有杯子）、溫度、濕度 |
| 判斷（現場） | ESP32：`esp32/main.py` | 距離比空杯位置近 3 cm 以上、連續 4 次 → 有杯子 → 水泵運轉 3 秒；杯子被拿走 → 立刻停止 |
| 傳送 | ESP32 → MQTT broker | 每 5 秒送出 `data`；`status`（`online`／`offline`，QoS 1、retain、LWT） |
| 接收 | Node-RED、電腦端 `src/main.py` | 各自訂閱 `data` |
| 判斷（資料） | 電腦端 `src/sensor_data.py` | 檢查訊息格式、依門檻產生警示 |
| 顯示 | Node-RED 儀表板 | 距離、杯數、溫度、濕度儀表；折線圖；online／offline；3 個指令按鈕 |
| 儲存 | 電腦端 `src/storage.py` | `data/log.csv`（每筆資料）、`data/summary.json`（統計） |
| 反向控制 | 儀表板／電腦 → `cmd` → ESP32 | `mute`、`unmute`、`led_test` |

**里程碑與「完成」的標準**

| 里程碑 | 「完成」的標準 | 狀態 |
|---|---|---|
| M1 規劃 | 情境、MVP、主題與 client ID 規則完成（`docs/topics.md`），並用真實 broker 驗證「錯誤主題被擋、正確主題收得到」（測試 B1–B6） | ✅ 完成 |
| M2 ESP32 程式 | 感測器、倒水邏輯、指令；假硬體測試 13/13；真實開發板測試 E1、E2、E5、E8–E10 | ✅ 完成 |
| M3 MQTT 串接 | 真實開發板的資料出現在 broker 與儀表板；斷電後 broker 發出 `offline`、重新供電後 `online`（E6） | ✅ 完成 |
| M4 Node-RED 儀表板 | `flow.json` 可匯入；儀表、圖表、按鈕用真實資料顯示 | ✅ 完成 |
| M5 電腦端 Python | 選單（`input()`、f-string）、存 csv／json、統計、遞迴重試；自動測試 6/6；用真實資料產生 `data/log.csv` | ✅ 完成 |
| M6 測試與文件 | 測試案例表、README、簡報；E3（拔 DHT）、E4（關 Wi-Fi）沒有執行，如實記錄 | ✅ 完成（E3、E4 除外） |
| M7 繳交 | 展示影片（本人配音，`video/demo.mp4`，約 7 分 13 秒，1920×1080 H.264）、AI 使用聲明、最終 ZIP；建議 12/22 前上傳，截止 2026-12-23 17:00 | ✅ 影片、AI 聲明、ZIP 已完成；⏳ 待上傳 |

**範圍取捨：** 這次一定要做的（MVP）是自動倒水、拿走杯子即停、狀態上傳與儀表板；
依水位停止、缺水警示、依日期的統計、多台機器留給未來，原因見上方。

## 2. 資料夾結構

```
README.md            專案說明（本檔）
slides/              簡報 PDF 與原始檔
video/demo.mp4       展示影片（檔案很大，只放在繳交的 ZIP 中，不上傳 GitHub）
src/                 電腦端 Python 程式（uv 管理）
esp32/               燒錄在開發板上的 MicroPython 程式
node-red/flow.json   從 Node-RED 匯出的 flow
docs/                爆炸圖、架構圖、主題規劃、接線表、測試案例、AI 使用聲明
```

## 3. 材料清單（BOM）與接線表

編號 (1)–(12) 與下方的爆炸圖（圖 3-1）相同；完整的接線表（每個零件腳位）見 [docs/wiring.md](docs/wiring.md)。
「型號」只寫有確認過的；其餘是通用零件，沒有記錄型號。

| # | 零件 | 型號／規格 | 數量 |
|---|---|---|---|
| 1 | ESP32 開發板 | ESP32 DevKit（CH340 USB 晶片） | 1 |
| 2 | 超音波感測器 | HC-SR04 | 1 |
| 3 | 溫濕度感測器（3 腳模組） | DHT11 | 1 |
| 4 | RGB LED（共陰極） | 通用規格，未記錄型號 | 1 |
| 5 | 電阻 | 220 Ω | 3 |
| 6 | 被動式蜂鳴器 | 通用規格，未記錄型號 | 1 |
| 7 | 單路繼電器模組（高電位觸發） | 通用 5 V 模組，未記錄型號 | 1 |
| 8 | 沉水式水泵 | 通用 5 V 規格，未記錄型號 | 1 |
| 9 | 麵包板 | 通用規格 | 1 |
| 10 | 杜邦線（公對公、母對公） | 通用規格 | 數條（未逐條清點） |
| 11 | USB 線（供電與燒錄） | 通用（可傳資料） | 1 |
| 12 | 透明塑膠盒（外殼／固定件） | 通用規格 | 1 |

**接線摘要**

| 零件 | ESP32 腳位 | 電壓 |
|---|---|---|
| HC-SR04（Trig / Echo） | GPIO18 / GPIO19 | 5 V |
| DHT11（DATA） | GPIO4 | 3.3 V |
| RGB LED 紅 / 綠 / 藍（各串 220 Ω） | GPIO16 / GPIO17 / GPIO5 | 3.3 V |
| 被動式蜂鳴器 | GPIO25 | 3.3 V |
| 繼電器（IN）→ 5 V 水泵 | GPIO26 | 5 V |

## 4. 系統架構圖與爆炸圖

![圖 4-1 系統與網路架構圖](docs/architecture.png)

![圖 3-1 爆炸圖](docs/exploded_view.png)

圖 3-1：爆炸圖。分三層（外殼與偵測、控制板與連線、指示與執行），標出每個零件的編號、型號、數量、腳位（GPIO ↔ 零件腳位）與工作電壓（3.3 V／5 V），
另外畫出麵包板、杜邦線、USB 供電與外殼（塑膠盒）。

資料流向：**HC-SR04、DHT11（量測）→ ESP32（傳送）→ Wi-Fi → MQTT broker → Node-RED（接收、顯示）→ 瀏覽器**；
指令反向：**儀表板按鈕 → broker → ESP32（執行）**。

## 5. MQTT 主題表

| 主題 | 方向 | Payload | QoS | Retain |
|---|---|---|---|---|
| `D1478228/aita/esp32/water/data` | ESP32 → broker | JSON：`sid, status, cups, distance, temp, hum` | 0 | 否 |
| `D1478228/aita/esp32/water/status` | ESP32 → broker | `online` / `offline`（LWT） | 1 | 是 |
| `D1478228-nr/aita/esp32/water/cmd` | Node-RED → ESP32 | `mute` / `unmute` / `led_test` | 1 | 否 |
| `D1478228-pc/aita/esp32/water/cmd` | 電腦 → ESP32 | `mute` / `unmute` / `led_test` | 1 | 否 |

選擇 QoS／retain 的理由、斷線時的行為，以及伺服器規則（主題必須以裝置名稱開頭），見 [docs/topics.md](docs/topics.md)。

## 6. 安裝與執行步驟

需要：[uv](https://docs.astral.sh/uv/)、Thonny（燒錄 ESP32）、已安裝 `@flowfuse/node-red-dashboard` 的 Node-RED。

**A. 電腦端程式**

```powershell
uv sync
copy src\pc_config.example.py src\pc_config.py     # 再打開 pc_config.py 填入 MQTT 帳號密碼
uv run src/test_logic.py                           # 自動測試（不需要硬體）
uv run src/test_esp32_logic.py                     # 用假硬體測試 ESP32 程式的邏輯
uv run src/main.py                                 # 選單：1 接收並存檔、2 統計、3 傳送指令
```

**B. ESP32**（硬體與接線維持不變）

1. 在 Thonny 中把 `esp32/wifi_config.example.py` 複製成 `wifi_config.py`，填入 Wi-Fi 與 MQTT 帳號密碼，存到開發板上。
2. 把 `esp32/main.py` 存到開發板（Save as → MicroPython device → `main.py`）。
3. 按 EN 鍵重新啟動，程式會自動執行。LED 顏色：紫色＝啟動中、綠色＝等待杯子、藍色＝倒水中、紅色＝杯子被拿走。

**C. Node-RED**

1. 選單 → Import → 選擇 `node-red/flow.json` → Import。
2. 雙擊 MQTT-in 節點 → 點 server `clearsky_8883` 旁的鉛筆 → Security 分頁 → 輸入課程提供的 Username 與 Password → Update → Deploy。
3. 開啟儀表板：`http://127.0.0.1:1880/dashboard/data`。

## 7. 尚待改善之處與未來工作

- **倒水依時間而非水位。** 超音波感測器裝在上方，只看得到杯口，因此每杯固定倒 3 秒（`POUR_SECONDS`）。
  未來可加入水位感測器或電子秤。
- **HC-SR04 的 Echo 腳輸出約 5 V，但 ESP32 的 GPIO 是 3.3 V。** 目前電路讀值穩定；
  較安全的做法是加一個分壓電路。依需求，硬體維持不變。
- **水泵已在有人監看下實際加水測試**（測試案例 E1、E2、E10），但每次倒水的實際水量與秒數尚未量測記錄。
- **DHT11 拔除（E3）與 Wi-Fi 中斷（E4）沒有在真實開發板上測試**（只有電腦端假硬體測試涵蓋程式邏輯）。
  ESP32 斷電後 broker 發出 `offline`、重新供電後回到 `online`（E6）已用電腦端訂閱程式確認；儀表板畫面該次沒有截圖。
- `data/log.csv` 與 `data/summary.json` 是電腦端程式用真實資料產生的範例（11 筆，皆為 `ready` 狀態，杯數 0）；沒有涵蓋倒水過程。
- ESP32 離線時按下的指令會遺失（乾淨工作階段）；儀表板會顯示 `offline` 讓使用者知道。
- 長期資料目前只有簡單統計（平均、最大、最小）來自 `data/log.csv`，尚未畫出依日期的圖表。

## 8. 參考資料與 AI 使用聲明

參考資料：課程各週投影片（MQTT、Node-RED Dashboard 2.0）；MicroPython `umqtt.simple` 文件；`paho-mqtt` 2.x 文件；`uv` 文件。

**AI 使用聲明：** 使用的工具是 Claude（Claude Code，產生程式與文件草稿、協助草擬簡報與影片講稿、除錯）與 ChatGPT（檢查 GitHub 儲存庫並指出缺漏；提供錄影時參考的中文句子、拼音與錄影步驟建議）。影片中的說明是學生本人以自己的聲音錄製，沒有 AI 配音。
具體內容（AI 做了什麼、沒做什麼、學生自己做並驗證了什麼）見 [docs/ai_declaration.md](docs/ai_declaration.md)，與簡報最後一頁相同。

測試案例與結果：[docs/test_cases.md](docs/test_cases.md)。
