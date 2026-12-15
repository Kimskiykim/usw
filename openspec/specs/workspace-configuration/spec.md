# Спецификация workspace-configuration

## Purpose
Определяет безопасные версионированные project roots, используемые USW.
## Requirements
### Requirement: Версионированная общая конфигурация
USW SHALL выбирать shared artifact behavior из project-root `usw.yaml`, где
`schema_version`, shared artifact root, flow root и review root имеют
детерминированный смысл. Defaults v1 SHALL быть shared root `usw`, flow root
`usw/flows` и review root `usw/reviews`.

`artifacts.provider` и `refinement.root` MUST NOT быть активными v1
configuration fields.

#### Scenario: Инициализация проекта без configuration
- **WHEN** пользователь инициализирует USW в проекте без `usw.yaml`
- **THEN** USW создаёт v1 configuration с безопасными default roots

#### Scenario: Неподдерживаемая версия configuration
- **WHEN** USW читает `usw.yaml` с неподдерживаемым `schema_version`
- **THEN** он сообщает версию и не записывает managed artifacts

#### Scenario: Legacy refinement root присутствует
- **WHEN** v1 configuration содержит `refinement.root`
- **THEN** field не управляет новыми sessions и никакая automatic migration
  shared refinement data не выполняется

#### Scenario: Legacy provider field присутствует
- **WHEN** v1 configuration содержит `artifacts.provider`
- **THEN** configuration отклоняется до managed writes с указанием удалить field

### Requirement: Корень проекта задаётся явно
USW SHALL использовать переданный корень открытого проекта буквально и MUST
NOT выбирать другой workspace по наличию `.git` в родительском каталоге.

#### Scenario: Проект вложен в другой Git repository
- **WHEN** USW получает вложенную открытую папку как project root
- **THEN** configuration и managed paths разрешаются внутри неё без ancestor
  discovery

### Requirement: Configured roots безопасны
USW MUST принимать только относительные пути корней артефактов, flow и
рецензий внутри проекта через реальные каталоги. До записи USW MUST отклонять
абсолютные пути, переходы к родителю, символические ссылки в управляемых
путях и конфликтующие корни записи.

#### Scenario: Configuration выходит за пределы проекта
- **WHEN** configured root является absolute или содержит parent traversal за
  пределы проекта
- **THEN** initialization завершается ошибкой без создания или изменения
  managed files

#### Scenario: Managed root является symbolic link
- **WHEN** configured artifact, flow, review или local managed path проходит через
  symbolic link
- **THEN** initialization отклоняет path без записи через link

#### Scenario: Artifact namespace содержит flow и review roots
- **WHEN** configuration использует `artifacts.root: usw` и default
  flow/review roots под `usw/`
- **THEN** ожидаемое containment принимается, потому что flow и review roots
  различны и не пересекаются друг с другом

#### Scenario: Writable roots пересекаются
- **WHEN** review root совпадает с flow root либо один writable root содержит
  другой недопустимым образом
- **THEN** configuration отклоняется как конфликтующая до любой managed write

### Requirement: Review collection использует настроенный root
USW SHALL хранить receipts под настроенным review root. Receipt MUST ссылаться
на reviewed subject и MUST NOT копировать reviewed artifacts.

#### Scenario: Создаётся review receipt
- **WHEN** review action создаёт receipt для проверенного subject
- **THEN** receipt записывается под configured review root

### Requirement: Инициализация не разрушает существующее состояние
Initialization SHALL создавать только отсутствующие USW artifacts и
MUST NOT перезаписывать существующие configuration, shared artifacts, review
receipts или developer-local state.

#### Scenario: Повторная инициализация workspace
- **WHEN** initialization снова запускается в валидном workspace
- **THEN** все существующие managed files остаются неизменными, а операция
  сообщает, что workspace уже существует

### Requirement: Developer-local state остаётся приватным
USW SHALL хранить enabled `.usw/HANDOFF.md` и clarification notes под `.usw/`,
а shared state — под configured artifact и review roots. Initialization SHALL
создавать `.usw/.gitignore` как локальный default, но Git tracking policy SHALL
принадлежать пользователю и MUST NOT блокировать initialization.

#### Scenario: Local state уже tracked
- **WHEN** initialization обнаруживает существующий tracked `.usw/**` entry
  либо custom ignore rules
- **THEN** он сохраняет state и продолжает initialization без изменения
  repository tracking policy

### Requirement: Handoff включается top-level boolean
`usw.yaml` SHALL принимать необязательное top-level поле `handoff` только как
boolean. Отсутствующее поле SHALL означать `true`; schema version остаётся `1`.

#### Scenario: Обратно совместимая configuration
- **WHEN** существующий `usw.yaml` не содержит `handoff`
- **THEN** USW включает handoff

#### Scenario: Handoff явно отключён
- **WHEN** `handoff: false`
- **THEN** run, init, handoff и resume не требуют, не читают и не изменяют `HANDOFF.md`

#### Scenario: Неверный тип
- **WHEN** `handoff` является строкой, числом или mapping
- **THEN** configuration validation завершается наблюдаемой ошибкой

### Requirement: Недопустимая scalar структура отклоняется до записи
Чтение `usw.yaml` SHALL завершаться `invalid_config` до managed writes при
неподдерживаемом block scalar или вложенном mapping под scalar. Некавычечные
заголовки `|` и `>` с модификаторами также MUST отклоняться. Отступ MUST
сохранять принадлежность поддерживаемых mapping: вложенный текст MUST NOT
становиться управляющими ключами родительского mapping.

#### Scenario: Block scalar содержит handoff
- **WHEN** неизвестное поле `notes: |` содержит вложенный `handoff: false`
- **THEN** конфигурация отклоняется с `invalid_config`, существующие bytes
  сохраняются и managed artifacts не создаются

#### Scenario: Block scalar содержит flow root
- **WHEN** неизвестное поле с literal или folded block scalar содержит
  вложенные `flows:` и `root: embedded-text`
- **THEN** конфигурация отклоняется до записи в default или указанный в тексте root

#### Scenario: Обычный scalar получает дочерний mapping
- **WHEN** после `notes: ordinary text` следует более глубоко вложенный
  `handoff: false` либо `flows:` с `root`
- **THEN** чтение завершается `invalid_config` до managed writes

#### Scenario: Shared authoring и Handoff читают недопустимую структуру
- **WHEN** shared authoring разрешает configured flow root либо Handoff проверяет capability
  по конфигурации с такой недопустимой scalar структурой
- **THEN** caller сообщает ошибку конфигурации и не выполняет managed mutation

### Requirement: Допустимые неизвестные поля инертны
USW SHALL игнорировать неизвестные поля, синтаксически допустимые в
поддерживаемом mapping/scalar subset v1, сохраняя исходный `usw.yaml`
byte-for-byte. Эти поля MUST NOT менять managed roots или effective `handoff`.

#### Scenario: Неизвестные scalar и mapping сохранены
- **WHEN** конфигурация содержит обычный неизвестный scalar либо неизвестный
  mapping с вложенными именами `handoff` и `flows`
- **THEN** применяются только действительные настройки v1, а содержимое
  неизвестного поля не влияет на managed artifacts

#### Scenario: Известное поле следует после неизвестного mapping
- **WHEN** после допустимого неизвестного mapping отступ возвращается к
  top-level `handoff: false` или поддерживаемому custom root
- **THEN** эта действительная настройка применяется по прежнему контракту

### Requirement: Однострочные ключи и значения в кавычках
USW SHALL декодировать ключи и строковые значения `usw.yaml` по одним правилам.
В одинарных кавычках два апострофа означают один апостроф. Двойные кавычки
используют синтаксис строк JSON. Строки с управляющими символами U+0000–U+001F
или одиночными суррогатами недопустимы. Значение в кавычках остаётся строкой.
После закрывающей кавычки значения допустим только комментарий через пробел
или конец строки. Ошибка синтаксиса MUST приводить к `invalid_config`
с номером строки до записи.

#### Scenario: Ключ управляет настройкой независимо от кавычек
- **WHEN** конфигурация содержит `"handoff": false`
- **THEN** Init и Begin не читают и не создают состояние handoff

#### Scenario: Сигнатура UTF-8 и неподдерживаемые формы
- **WHEN** перед первым ключом стоит один BOM
- **THEN** USW учитывает ключ при выборе настройки и проверке дубликатов
- **AND** теги, якоря, ссылки YAML и нештатные разделители строк отклоняются до записи

#### Scenario: Ключ проверяется после декодирования
- **WHEN** два ключа в одном отображении декодируются в одно имя либо
  в `artifacts` задан ключ `"provider"`
- **THEN** USW отклоняет конфигурацию с `invalid_config` до записи

#### Scenario: Экранированный символ в имени каталога
- **WHEN** `flows.root` равен `'team''s flows'` либо `"team\u0020flows"`
- **THEN** соответствующий каталог называется `team's flows` либо `team flows`

#### Scenario: Незавершённая строка или неизвестное экранирование
- **WHEN** ключ или значение содержит непарную открывающую кавычку либо
  неподдерживаемое экранирование в двойных кавычках
- **THEN** USW возвращает `invalid_config` с номером строки и сохраняет дерево проекта

### Requirement: Корни записи не пересекаются за пределами разрешённого вложения
Корни flow и рецензий MAY находиться внутри `artifacts.root`, если они
различны и не пересекаются друг с другом. Любое другое совпадение или
вложение корней записи друг в друга, а также совпадение или пересечение
с корнем проекта, `.git` либо `.usw` MUST считаться конфликтом.

#### Scenario: Общий корень попадает в локальное состояние
- **WHEN** корень общих flow находится внутри `.usw`
- **THEN** USW отклоняет конфигурацию до записи
