# Review receipt: {{review_id}}

- Gate: `{{internal_or_transition}}`
- Owner role: `{{analysis_development_or_testing}}`
- Subject: `{{typed_subject}}`
- Reviewed scope: {{reviewed_scope}}
- Previous attempt or receipt: {{previous_or_none}}
- Reviewer: {{reviewer}}
- Verdict: `{{accepted_or_rejected}}`
- Timestamp: {{timestamp}}
- Evidence IDs or observed verification: {{evidence_or_verification}}
- Findings: {{findings_or_none}}

<!--
На каждую попытку создать новую квитанцию. Добавлять поля по предмету ревью.

Для task с Artifact model: v1 указать Artifact model, Contract identity
(текущая Contract revision из task.md), Product source identity
(вычисленный USW-SOURCE-V1 для проверенной версии) и фактические Evidence IDs.
Сверить ревизию и источник у каждой записи. Не утверждать готовность
при пропуске, устаревшем доказательстве или неподтверждённом результате.

Для task с Artifact model: legacy указать Artifact model и Contract identity
(sha256: и SHA-256 исходных байтов task.md). Дать ссылки на наблюдавшиеся
проверки. Не дописывать Contract revision, Product source identity и ID v1.
Для change и refinement опустить поля задачи.

Только для Gate: transition добавить Sender и Receiver. Owner role — Receiver.
Для Gate: internal оставить текущую роль без Sender и Receiver.

Ссылаться на единый источник через [описание](относительный-путь).
В таблице ниже отсортировать проверенные артефакты по пути от корня проекта.
Включить каждый источник, для задачи также task.md. Сверить SHA-256 исходных
байтов каждого файла. Не дублировать полные тексты или выдумывать значения.
-->

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `{{project_relative_path}}` | `{{sha256_raw_bytes}}` |
