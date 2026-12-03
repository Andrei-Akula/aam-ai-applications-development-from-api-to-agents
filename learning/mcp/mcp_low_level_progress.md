# Learning Progress — MCP низкоуровнево

**Topic:** MCP (Model Context Protocol) на уровне протокола (wire level)
**Goal:** сдать/защитить `t10_mcp_advanced`, уметь объяснить Client-Server Communication Lifecycle и фазы Operation: Discovery / Action
**Level:** старт — «пользовался только готовым SDK»
**Tempo:** 20–30 мин/день → один блок за сессию
**Deadline:** нет

## Blocks

| # | Block | Status | Last Review | Next Review |
|---|-------|--------|-------------|-------------|
| 0 | Frames: JSON-RPC 2.0, request/response/notification, транспорты, три примитива | 🟢 mastered | 2026-11-05 (review ok) | 11-07 / 11-11 |
| 1 | Session lifecycle: `initialize` → `notifications/initialized` → `Mcp-Session-Id` → shutdown | 🟢 mastered (с поправкой) | 2026-11-05 (review ok) | 11-07 / 11-11 |
| 2 | Operation / **Discovery**: `tools/list`, `inputSchema`, пагинация `cursor`, `tools/list_changed` | 🟡 explained, recall слабый | 2026-11-05 | 11-06 / 11-08 / 11-12 |
| 3 | Operation / **Action**: `tools/call`, `{name, arguments}`, `{content[], isError}`, SSE-ответ | 🟡 explained, recall слабый | 2026-11-05 | 11-06 / 11-08 / 11-12 |
| 4 | Сквозной trace + 5 отказов: нет `Accept`, нет session id, вызов до `initialized`, протухшая сессия, неизвестный tool | 🟡 explained, recall слабый | 2026-11-05 | 11-06 / 11-08 / 11-12 |

## Weak Areas (повторить первым делом)

1. **Условия и квалификаторы проговариваются не до конца** (главная закономерность после `check` 2026-11-05):
   - `notifications/tools/list_changed` законна **только** при согласованной capability `tools.listChanged: true`;
   - `Accept` обязан содержать **оба** типа, потому что сервер сам выбирает JSON или SSE.
2. **Точность имён на проводе:** писать `result`, а не `results`; `id` живёт в **теле** JSON-RPC, а в заголовках — `Mcp-Session-Id`. «Пустой id» ≠ «заголовок отсутствует».
3. **Последовательность не достраивается до конца.** На 404: не только `initialize`, но и `notifications/initialized`, и **повтор исходного запроса** (+ повторное `tools/list`). Забывается чаще всего именно `notifications/initialized`.
4. **«Почему» слабее, чем «что».** Почему `id=999999` — это `isError`, а не `-32602`: запрос корректен (tool есть, аргументы по схеме), спека относит «invalid input data / API failures / business logic» к tool execution errors, а `-32602` — к «Invalid arguments» уровня запроса.
5. **Три уровня ошибок** (закреплено, но повторять): HTTP `404` = сессия мертва; `-32601` method not found / `-32602` invalid params; `result.content` + `isError: true` = инструмент упал.
6. **`await` на синхронном клиенте:** `commons/user_service/client.py` на `requests` → `await` даёт `TypeError`; в t10/t11 вызов без `await` внутри `async def`.

## Session Notes

- 2026-11-04: блок 0 (frames) — аналогия «бланк в ПВЗ + номерок» подтверждена. Блок 1 (lifecycle) — аналогия «проходная и пропуск».
- Найдена и разобрана серая зона спеки по повторному `initialize` (вопрос ученика) — с проверкой текста 4 ревизий спеки.
- **Практика (не план):** полностью реализован `t10_mcp_advanced` (10 файлов, все `#TODO` закрыты) и приведён к спеке:
  - 404 вместо 400 на неизвестную/убитую сессию; `initialize` с заголовком сессии → 400;
  - неизвестный метод → `-32601`, неизвестный tool → `-32602 Unknown tool: <name>`;
  - `DELETE /mcp` → 204; клиент сам реинициализируется на 404;
  - error-тела без `result: null`, `id` = id запроса.
- Проверено вживую: полный lifecycle через curl, все 5 инструментов на mock user service, `isError`-путь, авто-recovery клиента после `DELETE`, реальный LLM-ход (`tool_calls` → `tools/call` → ответ).
- 2026-11-05: блоки 2 (Discovery), 3 (Action), 4 (trace + отказы) объяснены. Закрыт слабый пункт «повторный `initialize`» (ответ `400` без заголовка — верно).
- **`check` 2026-11-05 (5 вопросов, без подсказок):** ① заголовки — факт верный, «почему оба» не отвечено; ② верно по сути, оговорка про место `id`; ③ пагинация верно, условие `listChanged` пропущено; ④ верно по смыслу, но `results` вместо `result` и «почему не `-32602`» не сформулировано; ⑤ `404` + re-init верно, полная последовательность и «забытый шаг» — нет.
- Итог `check`: **2 из 5 чисто, 3 неточно**. Паттерн — узнавание вместо воспроизведения; на проводе имена и последовательности значат больше, чем общий смысл.
- `practice` (Socratic) по слабым пунктам 1–4 — следующий шаг.

## Окружение (на 2026-11-04, всё остановлено — поднимать заново)

- **user service:** docker `t10_mcp_advanced-userservice-1` на `8041`; сейчас `Exited (0)`. Поднять: `cd t10_mcp_advanced && docker compose up -d`.
- **MCP server:** `8006`. Фоновые процессы из этой сессии **не выживают** между ходами (харнесс шлёт `SIGTERM`; отделённый `setsid`-процесс тоже умер). Запускать в своём терминале:
  ```bash
  cd t10_mcp_advanced/mcp_server
  PYTHONPATH=../.. ../../.venv/bin/python -m uvicorn server:app --port 8006
  ```
  Без `--reload`: после правок `server.py` / `ums_mcp_server.py` — перезапуск.
- **Проверка, что всё живо:** `curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8041/health` → `200`; `POST /mcp` c `tools/list` без сессии → `400`.
- `t10_mcp_advanced`: 10 изменённых файлов, **не закоммичено**. Отдельно: `.postman/resources.yaml` изменён самим Postman, не трогать.

## Next Session (2026-11-05)

1. **Review (5 мин):** вопросы по блокам 0–1, включая новые коды ошибок и 404-семантику.
2. **Block 2 — Discovery:**
   - `tools/list` → `{tools: [{name, description, inputSchema}]}`, откуда берётся схема (`Pydantic.model_json_schema()`);
   - `inputSchema` как JSON Schema: `type/properties/required/$defs/$ref` (и почему вложенный `$defs` ломает `$ref` — уже поймали в `update_user`);
   - пагинация `cursor` / `nextCursor`;
   - `notifications/tools/list_changed`;
   - конвертация в OpenAI function-calling: `type: function` + `parameters` (см. `_add_server_tools` в `t10/agent/app.py`).
3. **Контрольные вопросы для повторения (задать без подсказок):**
   - Чем notification отличается от request на уровне полей и на уровне HTTP-ответа?
   - Что именно клиент обязан сделать, получив 404 на `tools/call`?
   - Почему неизвестный tool — это `-32602`, а не `isError: true`?
   - Зачем нужен отдельный шаг `notifications/initialized`, если `initialize` уже вернул capabilities?
   - Где в `tools/list` лежит схема аргументов и чем она отличается от OpenAI `parameters`?