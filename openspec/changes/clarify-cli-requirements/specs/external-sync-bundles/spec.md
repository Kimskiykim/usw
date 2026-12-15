## MODIFIED Requirements

### Requirement: Target обязан стабильно материализовать текст с LF
Preflight SHALL выполняться в изолированной копии с `.git/info/attributes`
и действующей конфигурацией приёмника. Для `unchanged` сравнивать фактические
байты рабочего дерева реального приёмника. После staging система SHALL проверять итоговые
`text`/`eol`, применимые настройки, байты текстовых путей и отсутствие
неиндексированных расхождений во всём отслеживаемом дереве без доверия кешу stat.

#### Scenario: Конфигурация приёмника не гарантирует LF
- **WHEN** действует `core.autocrlf=true`, `eol=crlf`, системный CRLF на Windows без явного LF или иная несовместимость
- **THEN** система MUST вернуть `UNSAFE_STOP/LF_WORKTREE_UNSUPPORTED` до изменения реального приёмника

#### Scenario: Атрибуты только в info/attributes
- **WHEN** реальный target задаёт `f.txt eol=crlf` только в `.git/info/attributes`
- **THEN** preflight воспроизводит атрибут и отклоняет target до изменения

#### Scenario: Смена .gitattributes при unchanged-файлах
- **WHEN** снапшот меняет только `.gitattributes` на политику, способную материализовать `unchanged`-файлы с CRLF
- **THEN** постпроверка всего дерева фиксирует расхождение, и успех не объявляется на основании одного `verify_index`

#### Scenario: Несвязанный legacy CRLF в target
- **WHEN** patch меняет LF-путь, а другой неизменяемый target-путь содержит закоммиченный CRLF при стабильной byte-preserving политике
- **THEN** CR проверяется только для канонических postimage patch и несвязанный путь не блокирует `CLEAN_APPLY`

#### Scenario: Binary-атрибут не включён в patch scope
- **WHEN** source классифицирует CRLF blob через явный `-text`, но итоговый target index не содержит этот атрибут
- **THEN** preflight останавливается с `ATTRIBUTE_SCOPE_MISMATCH` и требует включить `.gitattributes` в scope

#### Scenario: Не-EOL отказ worktree
- **WHEN** канонический путь не может быть материализован байт-точно по причине, не связанной с EOL — коллизия регистра на ignorecase-файловой системе, недоступный для записи путь, нормализация имён
- **THEN** отчёт останавливается с `WORKTREE_INCOMPATIBLE`, а не с `LF_WORKTREE_UNSUPPORTED`, и называет фактическую причину
