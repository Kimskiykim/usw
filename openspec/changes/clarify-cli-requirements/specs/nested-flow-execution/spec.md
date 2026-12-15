## MODIFIED Requirements

### Requirement: Root executor создаёт nested execution context
После подготовки корневого вызова USW SHALL разрешать передавать именованный
flow как вложенную работу с идентификатором корня и меткой ветки.
При включённом handoff брать точный зарегистрированный ID из Begin, иначе
уникальный временный ID без сохранения и проверки по локальным файлам handoff.
Контекст MUST поступать от корневого исполнителя. Запрещено выводить его из
Markdown потомка или пользовательского ввода и давать общий селектор обхода
handoff.

#### Scenario: Root передаёт child flow
- **WHEN** активный root executor назначает именованный child flow субагенту
- **THEN** он передаёт nested context с точной root execution identity и branch
  label

#### Scenario: Handoff отключён
- **WHEN** root invocation работает с effective `handoff: false`
- **THEN** его nested context использует уникальную ephemeral root identity без
  чтения или изменения local handoff artifacts

#### Scenario: Пользователь запрашивает standalone nested mode
- **WHEN** активный root executor не предоставил nested context
- **THEN** USW считает запрос независимым root invocation и применяет обычную
  boundary Begin
