# Спецификация live-operation-state

## Purpose
Определяет optional routed recovery state для concurrent root operations
текстовых flows и read-only проверку parent для nested execution.

## Requirements

### Requirement: Generic handoff маршрутизирует text operations
При действующем `handoff`, равном `true`, `.usw/HANDOFF.md` SHALL быть проверенным
Markdown-маршрутизатором (router) от каждого точного ID операции к одному
сгенерированному относительному пути в `.usw/handoffs/`. Регистрацию определяет
наличие маршрута. Пустая таблица означает отсутствие зарегистрированной работы.
Документ операции (operation document) SHALL служить первичным источником
(authoritative) изменяемого статуса и данных восстановления (recovery content).

#### Scenario: Новая root operation
- **WHEN** root flow безопасно загружен и Begin создаёт уникальную operation
  identity
- **THEN** его operation document со status `in_progress` и router entry
  записываются атомарно и проверяются по exact bytes до model execution

#### Scenario: Естественная pause
- **WHEN** одна root model явно останавливается до завершения
- **THEN** Outcome записывает `paused`, текущую position и одно next action в
  operation document этого root и обновляет его человекочитаемое представление
  в router

#### Scenario: Контекст незавершённой проверки
- **WHEN** проверка останавливается до завершения
- **THEN** Outcome сохраняет в Done проверенные элементы и существенные
  результаты, в Checks и References — проверки и их источники либо ссылку на
  уже сохранённый подробный отчёт, а в Current position — остаток работы
- **AND** исполнитель сверяет перечитанный Outcome с результатами, которые
  сообщает человеку, и сообщает о несохранённых существенных сведениях
- **AND** при разрешённом продолжении исполнитель учитывает этот контекст,
  проверяет актуальность используемых источников, не утверждает неизменность
  без сопоставимой версии и указывает причину повтора при изменении,
  недоступности источника или недостаточности сохранённых доказательств

#### Scenario: Незавершённый частичный анализ
- **WHEN** flow вернул `partial`, обязательный анализ не закончен и исполнитель
  ставит работу на паузу для продолжения
- **THEN** Outcome записывает `paused`, исходный `partial`, проверенную часть,
  непроверенный остаток и следующий шаг

#### Scenario: Частичный результат из-за внешнего препятствия
- **WHEN** обязательная часть работы недоступна из-за внешнего препятствия,
  которое ответ человека в текущем диалоге не устраняет
- **THEN** Outcome записывает `blocked`, исходный результат, остаток и причину

#### Scenario: Завершённый отчёт с ограниченным охватом
- **WHEN** запрос и условия flow выполнены отчётом об имеющихся данных, а его
  предметный результат указывает ограниченный охват
- **THEN** Outcome записывает `completed` и сохраняет ограничения и исходный
  предметный результат, не утверждая, что непроверенная область проверена

#### Scenario: Nested branches участвуют в root outcome
- **WHEN** nested flows возвращают results до natural stop своего root
- **THEN** только этот root executor записывает Outcome своей operation и
  включает фактический nested progress, необходимый для recovery

### Requirement: Неподдерживаемое содержимое HANDOFF отклоняется
При включённом handoff runtime SHALL проверять `.usw/HANDOFF.md` только как
router. Иной формат, включая прежний generic single-state HANDOFF, SHALL
отклоняться ошибкой валидации без изменения bytes `.usw/HANDOFF.md`, operation
documents и candidates и без автоматического преобразования состояния.

#### Scenario: Файл другого формата
- **WHEN** handoff-команда читает файл, который не является валидным router
- **THEN** команда возвращает ошибку валидации, а bytes HANDOFF, operation
  documents и candidates остаются неизменными

#### Scenario: Старый single-state HANDOFF
- **WHEN** команда получает прежний single-state HANDOFF со status `idle`
  или non-idle status
- **THEN** файл отклоняется без преобразования в router и без создания
  operation document

### Requirement: Recoverable state требует explicit finish
Операции со статусом `in_progress`, `paused`, `blocked` или `decision_required`
SHALL оставаться зарегистрированными до Finish по точному идентификатору
или явно запрошенного `cleanup --all`. Они MUST NOT блокировать Begin
независимой корневой операции. Операции `failed` и `completed` SHALL оставаться
доступными для просмотра до явного Finish или Cleanup. Новый Begin MUST
создавать отдельную операцию, сохраняя чужое конечное состояние.

#### Scenario: Тот же flow получает новый input
- **WHEN** существует recoverable operation и тот же flow начинается с новым input
- **THEN** Begin регистрирует отдельную operation identity, не изменяя первую
  operation

#### Scenario: Nested flow использует свой active root
- **WHEN** nested context называет точную зарегистрированную recoverable root
  operation
- **THEN** read-only parent check проходит без создания или изменения durable
  state

#### Scenario: Nested flow указывает terminal root
- **WHEN** nested context называет root operation со status `failed` или
  `completed`
- **THEN** child execution останавливается без изменения router или operation
  documents

#### Scenario: Новый flow следует после terminal outcome
- **WHEN** одна зарегистрированная operation имеет status `failed` или
  `completed`, а другой root flow начинается
- **THEN** регистрируется новая operation со status `in_progress`, а terminal
  outcome остаётся доступным для inspection

#### Scenario: Terminal operations очищаются вместе
- **WHEN** Cleanup без `--all` запрошен при зарегистрированных terminal и recoverable
  operations
- **THEN** удаляются только terminal routes и их exact files, а recoverable
  operations остаются зарегистрированными

#### Scenario: Прерванный invocation возобновляется
- **WHEN** Resume выбирает operation со status `in_progress` без terminal Outcome
- **THEN** он возвращает recovery context этой operation без автоматического
  повтора root или nested mutations

#### Scenario: Все операции очищаются явно
- **WHEN** пользователь вызывает `cleanup --all` при операциях в любых статусах
- **THEN** router становится пустым, документы и кандидаты всех зарегистрированных
  операций удаляются, а остальные файлы остаются неизменными

#### Scenario: Пустой журнал очищается повторно
- **WHEN** пользователь вызывает `cleanup --all` при пустом router
- **THEN** возвращается пустой список удалённых операций

### Requirement: Operation identity связывает flow, input и route
Идентификатор операции SHALL определяться источником и идентификатором flow,
хешем точного ввода и уникальным токеном запуска, созданным Begin. Проверенный
шестнадцатеричный суффикс идентификатора SHALL определять имя файла операции.
При каждом обращении к состоянию USW MUST проверять совпадение запрошенного
идентификатора с записью маршрута и идентификатором в документе.

#### Scenario: Input изменяется
- **WHEN** тот же flow запрашивается с другим input
- **THEN** его proposed operation identity и route отличаются

#### Scenario: Одинаковый invocation повторяется
- **WHEN** тот же flow и input запускаются снова
- **THEN** новый invocation token, operation identity и route отличаются от
  предыдущего запуска

#### Scenario: Приходит stale Outcome
- **WHEN** Outcome называет завершённую через Finish operation либо operation,
  отсутствующую в router
- **THEN** router и все зарегистрированные operations остаются неизменными, а
  stale writer отклоняется

#### Scenario: Сохранённый input изменён без изменения identity
- **WHEN** candidate Save изменяет decoded input, сохраняя прежние digest и
  operation identity
- **THEN** зарегистрированная operation остаётся неизменной, а candidate
  отклоняется

#### Scenario: Identity router и document расходятся
- **WHEN** router entry разрешается в operation document с другой embedded
  identity
- **THEN** доступ завершается ошибкой до mutation и ни один file не изменяется

### Requirement: Handoff transitions сериализованы
Begin, Outcome, Save, Finish и Cleanup SHALL выполнять весь переход от
чтения через проверку до записи под общей локальной блокировкой handoff
проекта на каждой поддерживаемой платформе. Сериализация MUST NOT зависеть
от механизма блокировок, отсутствующего хотя бы на одной из них.

#### Scenario: Два вызова Begin пересекаются
- **WHEN** два process concurrently создают разные operation identities
- **THEN** обе operations MAY быть зарегистрированы в сериализованных transitions
  без потери любой router entry

#### Scenario: Concurrent operations записывают Outcome
- **WHEN** два зарегистрированных roots concurrently достигают natural stops
- **THEN** каждый Outcome изменяет только свой exact operation document, а обе
  routes остаются зарегистрированными

#### Scenario: Begin останавливается до регистрации
- **WHEN** Begin не может подтвердить свою router entry после создания candidate
  operation document
- **THEN** model execution не начинается, а candidate удаляется при обработанной
  ошибке либо остаётся non-routable orphan после process crash

#### Scenario: Finish выбирает одну из двух operations
- **WHEN** Finish называет одну из двух зарегистрированных operation identities
- **THEN** удаляются только эта route и её exact files, а другая operation
  остаётся неизменной

#### Scenario: Save из очереди приходит после Finish
- **WHEN** candidate прежней operation сохраняется после удаления её route
- **THEN** все зарегистрированные operations остаются неизменными, а candidate
  отклоняется

#### Scenario: Handoff transition на платформе без POSIX locking
- **WHEN** любой handoff transition выполняется на поддерживаемой платформе,
  где нет `fcntl`
- **THEN** transition сериализуется locking primitive этой платформы, а его
  state files читаются и записываются через общую safe-access boundary

### Requirement: Отключённая capability не касается HANDOFF
Когда effective `handoff` равен `false`, initialization, root и nested execution,
Show, Resume, Save, Finish и Cleanup MUST NOT требовать, читать, создавать или
изменять `.usw/HANDOFF.md`, `.usw/handoffs/` либо operation-scoped candidate и
SHALL объяснять, что capability отключена.

#### Scenario: При отключении существует routed state
- **WHEN** существуют router или operation files, а configuration устанавливает
  `handoff: false`
- **THEN** каждый local handoff artifact остаётся byte-for-byte неизменным

### Requirement: Router поддерживает deterministic discovery
Show, Resume и Finish SHALL принимать точный идентификатор операции.
Без него они SHALL выбирать единственную зарегистрированную операцию,
при пустом маршрутизаторе сообщать об отсутствии работы, а при нескольких
маршрутах возвращать краткий проверенный список операций и требовать выбора.
Таблица маршрутизатора SHALL позволять сделать тот же выбор без открытия
сгенерированных файлов состояния.

#### Scenario: Зарегистрирована одна operation
- **WHEN** Resume вызывается без identity и существует ровно одна route
- **THEN** он показывает recovery context этой operation

#### Scenario: Зарегистрировано несколько operations
- **WHEN** Resume вызывается без identity и существует несколько routes
- **THEN** он возвращает их identities, flows и statuses без возобновления любой
  operation

#### Scenario: Exact Show после неполного обновления snapshot
- **WHEN** operation document уже содержит новый status, router snapshot
  устарел, а ошибка записи snapshot сохраняется
- **THEN** Show с exact identity возвращает status и content из валидированного
  operation document без попытки обновить router и без изменения state

#### Scenario: Exact Show не может проверить route
- **WHEN** router недоступен, невалиден или не подтверждает exact operation
- **THEN** Show возвращает ошибку, не читает document в обход route validation
  и не исправляет state

### Requirement: Проверка active parent остаётся read-only
USW SHALL предоставлять read-only handoff operation, которая подтверждает,
имеет ли exact identity зарегистрированный operation document со status
`in_progress`, `paused`, `blocked` или `decision_required`. Check MUST
использовать те же safe rules валидации router и operation, что и другие reads,
и MUST NOT изменять любой file при успехе или ошибке.

#### Scenario: Exact active parent проверен
- **WHEN** запрошенная identity соответствует зарегистрированной recoverable
  operation
- **THEN** verification проходит, а bytes router и operation остаются неизменными

#### Scenario: Stale parent проверен
- **WHEN** запрошенная identity отсутствует, не совпадает, является idle или
  terminal
- **THEN** verification завершается ошибкой, а каждый local handoff artifact
  остаётся неизменным

### Requirement: Operation document сохраняет bounded recovery context
Каждый новый документ операции SHALL содержать непустое однострочное поле
`Summary`, неизменяемое время начала `Started` с часовым поясом, время
последнего обновления `Updated` и раздел `Workspace`. В нём SHALL сохраняться
базовая ревизия Git при Begin либо при её недоступности явное состояние `unborn`,
`not-git` или `unknown`, переданные до запуска подсказки об ожидаемых записях
и изменения, фактически указанные в последнем Outcome. Оба списка могут
быть пустыми.

#### Scenario: Начинается новая operation
- **WHEN** Begin регистрирует routed operation
- **THEN** её document содержит bounded summary, одинаковые initial timestamps
  Started и Updated, observed base revision, expected write hints и не содержит
  observed changes

#### Scenario: Operation достигает outcome
- **WHEN** Outcome записывает natural stop и reported changed areas
- **THEN** Started, base revision и expected writes остаются неизменными, а
  Updated и observed changes отражают подтверждённый Outcome

#### Scenario: Git inspection завершается ошибкой
- **WHEN** Git metadata существует, но base revision проверить нельзя и
  repository не определён положительно как unborn
- **THEN** Begin записывает base revision как `unknown`, не заявляя unborn
  repository

### Requirement: Multi-operation discovery показывает human context
Когда зарегистрировано более одной operation, Show и Resume SHALL перечислять
summary, flow, status, start time, latest update time, exact operation identity
и state path каждой operation. Exact operation identity SHALL оставаться
единственным selector.

#### Scenario: Две operations используют один flow
- **WHEN** discovery находит несколько зарегистрированных operations с
  одинаковым flow name
- **THEN** их summaries и timestamps возвращаются вместе с разными exact
  operation identities без возобновления любой operation

### Requirement: Устаревшая форма operation document отклоняется
Runtime SHALL принимать только operation documents с обязательными `Summary`,
`Started` и `Workspace`. Старые документы без этих полей SHALL отклоняться
ошибкой валидации до изменения router, documents и candidates. Runtime MUST NOT
выводить недостающие поля из input или преобразовывать старый document при записи.

#### Scenario: Старый документ читается
- **WHEN** Show, Resume или parent verification получает зарегистрированный
  operation document без одного из обязательных recovery fields
- **THEN** операция возвращает ошибку валидации без изменения состояния

#### Scenario: Старый документ изменяется
- **WHEN** Begin, Outcome, Save, Finish или Cleanup затрагивает старый
  operation document без обязательных recovery fields
- **THEN** команда возвращает ошибку валидации, сохраняет router, documents
  и candidates и не записывает восстановленные исторические поля

#### Scenario: Старый candidate сохраняется
- **WHEN** Save получает candidate без обязательных recovery fields для
  актуального operation document
- **THEN** candidate отклоняется, а router, document и candidate остаются неизменными

### Requirement: Ручной handoff требует прямого вызова человека
Вне служебного вызова из flow USW SHALL активировать handoff только по прямому
вызову человеком команды, skill или явной просьбе использовать handoff.
Общие просьбы сохранить состояние или продолжить работу MUST NOT активировать
handoff и MUST NOT приводить к чтению или изменению его state.

#### Scenario: Общая просьба сохранить состояние
- **WHEN** вне flow пользователь просит сохранить состояние без обращения к handoff
- **THEN** агент обрабатывает обычный запрос сохранения, уточняя destination
  при необходимости, и не обращается к HANDOFF или operation documents

#### Scenario: Общая просьба продолжить работу
- **WHEN** вне flow пользователь просит продолжить работу, не вызывая handoff
- **THEN** агент не выполняет Show/Resume и не обращается к handoff state

#### Scenario: Пользователь прямо вызывает handoff
- **WHEN** человек вызывает `/usw-handoff`, `/usw-resume`,
  `$usw-manage-handoff` или явно просит использовать handoff
- **THEN** соответствующий режим выполняется по действующему контракту выбора
  operation и конфигурации

### Requirement: Служебный handoff внутри flow следует конфигурации
Прямой ручной вызов MUST NOT требоваться для служебных Begin/Outcome, read-only
parent verification и exact Show после ошибки Outcome, предусмотренных
контрактом запуска flow. Эти вызовы SHALL
следовать effective `handoff`; при `false` handoff state MUST NOT читаться или
изменяться.

#### Scenario: Flow запущен с включённым handoff
- **WHEN** пользователь запустил flow с effective `handoff: true`
- **THEN** runner выполняет предусмотренные контрактом служебные вызовы без
  отдельного ручного обращения к handoff

#### Scenario: Handoff отключён
- **WHEN** прямой ручной вызов или запуск flow имеет effective `handoff: false`
- **THEN** `.usw/HANDOFF.md`, operation documents и candidates не читаются и
  не изменяются

#### Scenario: Служебная проверка после ошибки Outcome
- **WHEN** root flow с effective `handoff: true` получил ошибку Outcome своей
  exact operation
- **THEN** runner выполняет read-only exact Show без отдельного ручного вызова,
  не активируя произвольные handoff-команды

### Requirement: Ошибка Outcome требует проверки сохранённого состояния
При ошибке Outcome root executor с effective `handoff: true` SHALL прочитать
exact operation через read-only Show. Он SHALL сообщить проверенные status и сохранённые сведения отдельно от
ошибки записи, сохраняя предметный результат в ответе. Если чтение не удалось,
он MUST явно сообщить невозможность подтвердить текущий status и сохранность
новых сведений. Он MUST NOT повторять Outcome, root или nested mutations
автоматически.

#### Scenario: Ошибка до обновления operation document
- **WHEN** operation имела `paused`, Outcome с новым результатом завершился
  ошибкой до изменения document и exact Show прочитал прежнее состояние
- **THEN** ответ сообщает проверенный `paused`, ошибку записи и какие новые
  результаты не найдены в сохранённом контексте, сохраняя их в ответе человеку
- **AND** исполнитель не объявляет `in_progress` по факту ошибки и не повторяет
  исполненные действия или Outcome автоматически

#### Scenario: Ошибка после обновления operation document
- **WHEN** Outcome записал `completed` и новый результат в document, затем
  обновление router snapshot завершилось ошибкой, а exact Show прочитал document
- **THEN** ответ сообщает проверенный `completed` и найденные сохранённые
  сведения, отдельно отмечая ошибку обновления router
- **AND** предметный результат не теряется и исполненные действия не повторяются

#### Scenario: Текущее сохранённое состояние проверить нельзя
- **WHEN** после ошибки Outcome exact Show также завершился ошибкой
- **THEN** ответ содержит предметный результат, обе ошибки и явно отделяет
  прежние подтверждённые факты от текущего неподтверждённого status и сохранности
  новых сведений
- **AND** исполнитель не объявляет сведения сохранёнными или утраченными без
  доказательств, не обходит validation и не повторяет изменения автоматически

### Requirement: Save проверяет обе версии перед записью
Show и Resume выбранной операции MUST возвращать `document_sha256` прочитанных байтов. Save MUST принимать `--base-sha256` и `--candidate-sha256`, сверять обе версии под блокировкой и при отсутствии версии или несовпадении сохранять роутер, документ и кандидат без изменений.

#### Scenario: Изменился исходник
- **WHEN** после Show другой клиент записал изменённый результат той же операции
- **THEN** старый Save отклоняется с `stale_operation`, даже при совпадении Updated

#### Scenario: Изменился кандидат
- **WHEN** переданный хеш отличается от хеша прочитанного корректного черновика
- **THEN** Save отклоняется с `stale_candidate` без автоматического повтора

#### Scenario: Обе версии совпали
- **WHEN** клиент сохраняет корректную правку текущей восстановимой операции
- **THEN** проверенный документ и таблица обновляются, после подтверждения удаляется только соответствующий кандидат

### Requirement: Буквальный ввод Begin
Begin SHALL принимать один позиционный ввод либо байты UTF-8 через `--input-stdin`. Пустой и двойной ввод MUST отклоняться до записи. Input и Workspace MUST экранировать U+0085, U+2028 и U+2029 как разделители внутри строк JSON.

#### Scenario: Ввод совпадает с управляющим аргументом
- **WHEN** Run передаёт возвращённый `resolve` текст `--help` через stdin
- **THEN** Begin регистрирует одну операцию и возвращает точный ID

#### Scenario: Строка с разделителем
- **WHEN** пользовательский ввод содержит разделитель Unicode
- **THEN** точный Show восстанавливает исходное значение и дайджест его байтов

### Requirement: Восстановление и проверяемые изменения маршрутов
USW MUST проверять дату и таблицу маршрутов до замены, сообщать ID, путь и причину повреждения документа и сохранять доступ к точному Show остальных операций при исправном роутере. Удалять при отказе разрешено только собственные неопубликованные файлы. Недопустимая ссылка или тип файла блокировки MUST останавливать переход.

#### Scenario: Повреждение одной операции
- **WHEN** дата в документе содержит обратную кавычку вместо T
- **THEN** общий Show сохраняет файлы без изменений и сообщает повреждённый маршрут
- **AND** восстановление требует проверенной копии и явного решения пользователя

#### Scenario: Разрешено продолжение
- **WHEN** пользователь уже разрешил продолжить конкретную восстановимую операцию
- **THEN** исполнитель сверяет версию flow и результаты предыдущих действий и продолжает тот же ID без второго Begin
- **AND** при изменении версии останавливается до исполнения и показывает расхождение

#### Scenario: Снятие маршрутов подтверждено, удаление файлов прервано
- **WHEN** после изменения таблицы не удалось завершить Finish или Cleanup
- **THEN** `partial_cleanup` перечисляет полные ID в `unregistered_operations`, `removed_operations` и `unconfirmed_operations`
- **AND** успешный Finish и Cleanup возвращают `removed_operations`

### Requirement: Таблица маршрутов показывает зарегистрированную работу
Маршрутизатор SHALL показывать читаемую человеком таблицу с кратким
описанием задачи, flow, последним статусом, временем обновления, точным
идентификатором и путём состояния каждой операции. Он SHALL явно показывать
команды Finish для одной операции и Cleanup для завершённых операций.
Таблица MUST быть единственным представлением маршрутов без требования
второго скрытого списка.

#### Scenario: Регистрация показана в таблице
- **WHEN** у двух операций одного flow разные идентификаторы
- **THEN** таблица показывает путь и статус каждой операции и позволяет выбрать одну для Finish

### Requirement: Документ операции содержит сведения для продолжения
Каждый документ операции SHALL содержать корневой flow, источник,
идентификатор flow, хеш ввода, идентификатор операции, статус, выполненную
работу, описание текущего положения, следующее действие, препятствие,
проверки и ссылки. Допустимы только `in_progress`, `paused`, `blocked`,
`decision_required`, `failed` и `completed`. Если нужны дополнительные
полномочия в корневом или вложенном flow, статус SHALL быть `decision_required`.

#### Scenario: Вложенному flow не хватает полномочий
- **WHEN** вложенная работа остановилась до получения разрешения
- **THEN** корневая операция получает статус `decision_required` и сохраняет препятствие

### Requirement: Outcome сохраняет границы частичного результата
При неполном охвате Outcome SHALL записывать исходный предметный результат
с явной пометкой результата flow и проверенную часть в `Done`, остаток и
причины в `Current position`, препятствие либо `none` в `Blocker`, следующий
шаг в `Next action`.

#### Scenario: Проверены только доступные данные
- **WHEN** проверена часть данных, остальные недоступны
- **THEN** сохранённый результат отделяет проверенную часть от остатка и указывает причину и следующее действие

### Requirement: Статус операции отражает причину остановки
Outcome SHALL отличать предметный результат flow от статуса операции,
определять статус по фактической причине остановки и условиям завершения
задачи без автоматического вывода из `partial`. Статус `completed` допустим
только при выполнении запроса и условий завершения flow, включая согласованный
отчёт с ограниченным охватом. При невосстановимой ошибке без продолжения
Outcome MUST записать `failed`, при устранимом внешнем препятствии — `blocked`.

#### Scenario: Продолжение после ошибки исключено
- **WHEN** flow вернул частичный результат и остановился из-за невосстановимой ошибки без возможности продолжения этой операции
- **THEN** Outcome сохраняет предметный результат и статус `failed`

### Requirement: Вложенный запуск связан с действующей корневой операцией
Восстановимая корневая операция MAY допускать вложенный запуск, переданный
её исполнителем с её точным текущим идентификатором. USW MUST отклонять
вложенный запуск для любого другого идентификатора или конечного состояния.

#### Scenario: Вложенный вызов указывает другую активную операцию
- **WHEN** исполнитель одной корневой операции передал идентификатор другой
- **THEN** USW отклоняет вложенный запуск

### Requirement: Прерывание не определяет сохранённый статус
Неожиданное прерывание или ошибка Outcome MUST NOT вызывать автоматический
повтор. Сохранённый статус SHALL определяться документом операции независимо
от факта ошибки.

#### Scenario: Прерывание после сохранения результата
- **WHEN** выполнение прервано после сохранения конечного статуса в документе
- **THEN** этот статус сохраняет силу, автоматического повтора нет

### Requirement: Cleanup ограничен зарегистрированными операциями
Без `--all` Cleanup SHALL удалять только зарегистрированные операции
`failed` и `completed`, сохраняя восстановимые. Явный `cleanup --all`
SHALL удалять все зарегистрированные операции независимо от статуса.
Cleanup MUST NOT удалять файлы продукта или незарегистрированные документы.

#### Scenario: В каталоге есть незарегистрированный документ
- **WHEN** пользователь вызывает `cleanup --all` при наличии документа без маршрута
- **THEN** документ без маршрута остаётся на месте

### Requirement: Ввод операции восстанавливается и проверяется при чтении
Begin MUST сохранять точный ввод в представлении, исключающем случайное
создание заголовков handoff. Каждое чтение операции в общем механизме handoff
MUST проверять соответствие декодированного точного ввода его хешу.

#### Scenario: Ввод содержит заголовок Markdown
- **WHEN** переданный Begin текст содержит строку, совпадающую с заголовком раздела handoff
- **THEN** новый раздел не возникает, а декодированный ввод соответствует исходному хешу

### Requirement: Переход требует действующего маршрута
Outcome, Save и Finish MUST называть ожидаемый идентификатор операции.
USW SHALL отклонять переход, если маршрут отсутствует, указывает
на другой идентификатор или больше не разрешает запрошенный переход.

#### Scenario: Маршрут больше не разрешает Save
- **WHEN** операция достигла конечного состояния после подготовки черновика
- **THEN** Save отклоняется даже при совпадении идентификатора

### Requirement: Begin подтверждает обе записи до запуска модели
Begin SHALL записать и проверить документ операции до регистрации.
Исполнение моделью MUST NOT начинаться до подтверждения записи документа
и маршрута.

#### Scenario: Документ не прошёл проверку
- **WHEN** Begin не смог подтвердить записанные байты документа
- **THEN** операция не регистрируется и модель не приступает к исполнению

### Requirement: Outcome обновляет представление после документа
Outcome SHALL обновлять только выбранный основной документ операции,
затем обновлять отображаемый статус в таблице маршрутизатора.

#### Scenario: Статус не записан в документ
- **WHEN** запись нового статуса в документ операции завершилась ошибкой до его изменения
- **THEN** таблица не показывает новый статус как сохранённый

### Requirement: Save ограничен черновиком выбранной операции
Save MUST использовать черновик конкретной операции и MUST NOT указывать
на незарегистрированную операцию, переписывать операцию в конечном состоянии,
менять её идентификатор или неизменяемый контекст.

#### Scenario: В черновике изменён неизменяемый контекст
- **WHEN** черновик меняет время начала зарегистрированной операции
- **THEN** Save отклоняет изменение неизменяемого контекста

### Requirement: Снятие регистрации предшествует удалению файлов
Finish SHALL снимать регистрацию только выбранного идентификатора.
Cleanup без `--all` SHALL снимать регистрацию операций `failed` и `completed`,
а с `--all` — всех зарегистрированных операций. Обе команды MUST сначала
снять регистрацию выбранных идентификаторов и лишь затем удалить только
соответствующие им документы операций и черновики.

#### Scenario: Снять регистрацию не удалось
- **WHEN** команда не смогла удалить выбранные маршруты из таблицы
- **THEN** документы и черновики всё ещё зарегистрированных операций не удаляются

### Requirement: Обновление таблицы в Show зависит от выбора операции
Без идентификатора Show MAY обновлять таблицу по основным документам
операций без изменения состава регистраций и состояния восстановления.
С точным идентификатором Show SHALL проверять маршрут и читать основной
документ операции без обновления таблицы и состояния восстановления.
Show MUST NOT обходить недоступный или невалидный маршрутизатор.

#### Scenario: Обновление таблицы при обзоре
- **WHEN** Show без идентификатора обновляет устаревшие статусы по документам
- **THEN** список зарегистрированных операций и их данные восстановления остаются прежними

### Requirement: Сводка и сведения о рабочем пространстве носят справочный характер
Значения Summary и Workspace MUST оставаться справочными. Они MUST NOT
менять идентификатор операции, давать права на запись или служить
заявлением об обнаружении либо принадлежности параллельных изменений продукта.

#### Scenario: Две операции ожидают запись в один файл
- **WHEN** подсказки в Workspace двух операций указывают один путь
- **THEN** ни одна операция не получает по подсказке права записи или владения файлом
