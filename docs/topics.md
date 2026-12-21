# MQTT 主題規劃

MQTT 伺服器（broker）：`mqtt.clearsky.idv.tw`，連接埠 **8883**（TLS），帳號與密碼由老師提供。

## 伺服器規則（已用實驗驗證）

課程的 MQTT 伺服器**只接受「主題開頭 = 發送者的 client ID」的發佈訊息**，
而且主題格式必須是 `<client ID>/aita/esp32/...`。不符合規則的訊息會被**默默丟棄**：
程式仍然顯示「已送出」，但沒有任何人收得到。因此每個發送訊息的裝置都有自己的 client ID，
它的主題一定以該 client ID 開頭。訂閱（subscribe）則沒有這項限制。

| 發送者 | Client ID | 允許的主題開頭 |
|---|---|---|
| ESP32 | `D1478228` | `D1478228/aita/esp32/` |
| Node-RED | `D1478228-nr` | `D1478228-nr/aita/esp32/` |
| 電腦程式（`src/main.py`） | `D1478228-pc` | `D1478228-pc/aita/esp32/` |

## 主題表

| 主題 | 方向 | Payload 範例 | QoS | Retain | 說明 |
|---|---|---|---|---|---|
| `D1478228/aita/esp32/water/data` | ESP32 → broker | `{"sid":"D1478228","status":"ready","cups":1,"distance":14.6,"temp":25,"hum":59}` | 0 | 否 | 待機時每 5 秒送一次，狀態改變時也送 |
| `D1478228/aita/esp32/water/status` | ESP32 → broker | `online` / `offline` | 1 | **是** | 連線時送 `online`；ESP32 斷線時由伺服器代送 `offline`（LWT） |
| `D1478228-nr/aita/esp32/water/cmd` | Node-RED → ESP32 | `mute` / `unmute` / `led_test` | 1 | 否 | 儀表板上的三個按鈕 |
| `D1478228-pc/aita/esp32/water/cmd` | 電腦 → ESP32 | `mute` / `unmute` / `led_test` | 1 | 否 | `src/main.py` 的選單 3 |

`data` 內的 `status` 欄位：`ready`（等待杯子）、`pouring`（倒水中）、`done`（倒水完成）、
`cup removed`（倒水途中杯子被拿走）、`remove cup`（等待把杯子拿開）。
`temp`、`hum` 或 `distance` 的值是 `null`，代表感測器讀取失敗。

## 為什麼這樣選擇

- **`data` 使用 QoS 0、不 retain。** 量測資料持續送出，掉一筆 5 秒後就有新的。
  不需要保留舊資料，否則晚加入的人會誤以為那是目前的數值。
- **`status` 使用 QoS 1 並 retain。** 這是「狀態」而不是量測值。晚打開儀表板的人
  也必須立刻看到機器是 `online` 還是 `offline`，所以要保留最後一筆。QoS 1 確保訊息有送到。
- **`cmd` 使用 QoS 1、不 retain。** 指令至少要送達 ESP32 一次。不 retain 是因為若保留，
  ESP32 每次重新開機都會再收到舊指令（例如 `mute`），但其實沒有人剛按下按鈕。
- **沒有「啟動水泵」的指令。** 遠端控制只有靜音／取消靜音與 LED 測試。水泵只在感測器看到杯子時才動作，
  因為水泵一旦被誤控制就可能造成損害。

## 斷線時會發生什麼事

- **ESP32 突然斷線：** 伺服器自動發佈 `offline`（遺囑訊息 LWT，retain）到 `status` 主題，
  儀表板顯示 `offline`。ESP32 重新連線後會發佈 `online`。
- **儀表板（Node-RED）斷線：** Node-RED 會自動重連；因為 `status` 有 retain，
  重連後立刻知道目前狀態。
- **ESP32 離線時按下的指令：** 指令會遺失，因為 ESP32 使用乾淨工作階段（clean session），
  伺服器不會保存指令留待之後傳送。使用者看到儀表板顯示 `offline`，等機器 `online` 後再按一次即可。

## 程式的故障處理

| 狀況 | ESP32（`esp32/main.py`） | 電腦程式（`src/`） |
|---|---|---|
| Wi-Fi 中斷 | `send_data` 偵測到後重新連線；機器仍正常倒水 | — |
| 連不上 broker | 捕捉錯誤、略過這次傳送、15 秒後重試（不會卡住倒水流程） | `connect_with_retry` 重試 5 次，等待 1、2、4、8 秒（遞迴） |
| DHT 感測器回傳錯誤 | `temp`／`hum` 維持 `None`，送出 `null`，並印出錯誤 | `check_alerts` 回報「DHT sensor read failed」，`summarize` 略過 `None` |
| 超音波沒有回音 | `measure_distance` 回傳 `None`，由迴圈處理 | `clean_number` 轉為 `None` |
| 訊息損毀／缺少欄位 | — | `parse_message` 回傳 `None`，略過該訊息 |
| 無法寫入檔案 | — | `storage` 捕捉 `OSError`、印出錯誤，程式繼續執行 |
