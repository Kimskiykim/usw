# Testing evidence: {{task_id}}

Writer authority: Testing only.

<!--
contract_revision взять из Contract revision соответствующего task.md.
source_identity вычислить для проверенной версии по USW-SOURCE-V1 из task.md.
Добавлять только выполненные проверки. Result — passed или failed.
При отсутствии подтверждённых значений сообщить пробел, строку не выдумывать.
При смене ревизии или продукта повторить проверки, прежние строки сохранить.
Перед передачей сверить итоговые байты с заданным парсером получателя,
если он определён. Проверить ID, обе версии и результаты.
В Finding кратко указать замечание либо none. Для отдельного доказательства
добавить здесь [источник](относительный-путь) и SHA-256 исходных байтов.
Полный текст хранить в одном месте, проверить ссылку и хеш из копии проекта.
-->

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| {{evidence_id}} | `{{contract_revision}}` | `{{source_identity}}` | `{{command}}` | {{result}} | {{finding_or_none}} | {{timestamp}} |
