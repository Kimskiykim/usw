# Спецификация execution-artifacts

## Purpose
Не заполнено — создано при архивации change
`establish-standalone-usw-workflow`. Заполнить Purpose после архивации.
## Requirements
### Requirement: Один владелец для каждого вида состояния исполнения
USW SHALL хранить завершение задач изменения только в `tasks.md`, стабильный
контракт и краткую историю попыток в `task.md`, факты локальных проверок
Development в `development-evidence.md`, независимые проверки и замечания
Testing в `testing-evidence.md`, решения людей при ревью и переходы между ролями
в неизменяемых review receipts. По `live-operation-state` локальный
`.usw/HANDOFF.md` служит как router, а контекст операции хранится в её документе
`.usw/handoffs/<operation-hex>.md`.

#### Scenario: Development выполняет проверку
- **WHEN** обязательная local verification действительно выполнена
- **THEN** её contract revision, source identity, command, result и timestamp
  записываются в `development-evidence.md`, а не выводятся из намерения агента

#### Scenario: Работа приостанавливается
- **WHEN** Development прерывает активную задачу до её завершения
- **THEN** текущая position и одно следующее действие записываются в exact
  operation document по `live-operation-state`, HANDOFF остаётся router,
  а shared task artifacts не получают выдуманный результат

### Requirement: Granular tasks имеют устойчивые контракты и краткую историю
Каждая исполнимая задача MUST иметь стабильный ID, уникальный в изменении,
и явное поле `Artifact model: legacy|v1`. Для задач, созданных после завершения
задачи 2.1 по внедрению шаблонов, обязательна модель `v1`. USW MUST NOT выводить
модель по отсутствию файлов или истории Git. Отметки завершения MUST находиться
только в `tasks.md` изменения.

#### Scenario: Создание исполнимой задачи после 2.1
- **WHEN** planning добавляет новую leaf task после завершения задачи 2.1
- **THEN** запись ссылается на task directory, чей `task.md` содержит все
  обязательные поля v1 contract, явно объявляет `Artifact model: v1` и не
  дублирует completion status

#### Scenario: Существующая задача сохраняет legacy model
- **WHEN** задача существовала до завершения 2.1
- **THEN** её `task.md` явно объявляет `Artifact model: legacy`, а validator не
  требует от неё созданных задним числом v1 evidence files

#### Scenario: Новая попытка repair
- **WHEN** blocking review открывает ранее завершённую coding task
- **THEN** в Milestone log добавляется новая попытка со ссылками на предыдущий
  receipt и новый source, не изменяя identity исходной версии контракта

### Requirement: Generic handoff не требует artifact roles
Generic handoff — router и operation documents по `live-operation-state` —
MUST оставаться developer-local и MUST NOT требовать typed subject, role,
write authority, shared evidence или review receipts. Он MUST NOT считаться
durable shared task history.

#### Scenario: Flow не использует OpenSpec artifacts
- **WHEN** text flow приостанавливается
- **THEN** operation document сохраняет достаточный narrative recovery context
  по `live-operation-state` без создания shared artifacts

### Requirement: Development и Testing ведут раздельное evidence
Единственным автором `development-evidence.md` задачи MUST быть Development,
а `testing-evidence.md` — Testing. Роль MUST NOT менять доказательства
другой роли. Каждая запись MUST включать стабильный ID, редакцию контракта,
идентификатор исходников, выполненную проверку, результат и отметку времени.
Testing MUST также указать замечание либо явно зафиксировать его отсутствие.

#### Scenario: Testing проверяет новый source
- **WHEN** Testing выполняет независимый check после изменения implementation
- **THEN** оно добавляет новую entry в `testing-evidence.md` и не изменяет
  прежнее Development evidence

#### Scenario: Source изменился после успешной проверки
- **WHEN** новая source identity инвалидирует ранее успешную verification
- **THEN** всё Development и Testing evidence задачи сохраняется как stale, а
  task не может быть завершена повторно до всех обязательных checks для текущего
  source

### Requirement: Source identity описывает полный конечный product tree
Идентификатор исходников v1 MUST быть SHA-256 канонического манифеста полного
конечного дерева продукта в рабочем каталоге без OID коммита.
Формат — `usw-source-v1:<lowercase-hex-sha256(manifest-bytes)>`.
Для доказательств, рецензий, снимка возобновления и Delivery USW MUST
использовать один и тот же манифест.

#### Scenario: Product file изменён до commit
- **WHEN** tracked product file изменён либо добавлен Git-visible untracked file
- **THEN** canonical source digest меняется и всё evidence v1 task против
  прежнего digest считается stale

#### Scenario: Workflow record изменён
- **WHEN** изменяется evidence, receipt, `.usw/HANDOFF.md` или другой file под
  configured workflow root
- **THEN** product source digest остаётся прежним и не самоинвалидируется

#### Scenario: Workflow-only commit изменяет HEAD
- **WHEN** commit изменяет только исключённые workflow artifacts
- **THEN** полный product manifest и source ID остаются прежними, несмотря на
  новый commit OID

### Requirement: Завершение coding task ограничено ответственностью Development
Development MUST отмечать задачу v1 выполненной только при выполнении
критериев готовности, завершении применимых операций и наличии актуальных
успешных доказательств Development по всем обязательным локальным проверкам.
Для ранее созданной задачи legacy MUST выполняться её явно сохранённый
контракт и фактическая проверка без выдуманных доказательств v1.
Для обеих моделей отметка MUST NOT означать приёмку человеком, Testing или Delivery.

#### Scenario: Проверка запланирована, но не выполнена
- **WHEN** implementation выглядит завершённой, но обязательная local
  verification не имеет выполненного результата
- **THEN** coding task остаётся незавершённой, а Development evidence не
  содержит выдуманного успешного факта

#### Scenario: Development завершён до Testing
- **WHEN** coding task удовлетворяет своему контракту и обязательным local checks
- **THEN** Development отмечает её выполненной, но работа всё ещё требует
  применимых human review, Testing и Delivery gates

### Requirement: Blocking finding повторно открывает исходную coding task
Если human review или Testing показывает, что отмеченная coding task не
удовлетворяет исходным scope, result или definition of done, Development MUST
изменить её checkbox с `[x]` на `[ ]`, начать новую attempt, выполнить repair и
verification и только затем отметить задачу снова. Старые evidence entries и
receipts MUST сохраняться. Независимый новый scope MUST стать новой задачей
только после подтверждения пользователя.

#### Scenario: Finding входит в исходный контракт
- **WHEN** reviewer фиксирует blocking finding против исходного `task.md`
- **THEN** та же coding task повторно открывается и получает новую attempt без
  создания искусственной новой задачи

#### Scenario: Finding предлагает независимое улучшение
- **WHEN** предложение не требуется исходным контрактом задачи
- **THEN** текущая task не открывается повторно, а новый scope сначала
  предлагается пользователю

### Requirement: Replanning сохраняет факты без отдельного plan artifact
Replanning MAY заменять неподтверждённые или pending действия в exact operation
document по `live-operation-state`, но MUST сохранять подтверждённые факты, Milestone log,
evidence и receipts. Изменение stable task contract MUST создавать новую
contract revision и инвалидировать всё Development и Testing evidence задачи.
Изменение только порядка локальных операций MUST NOT менять contract revision
или freshness evidence.

#### Scenario: Оставшаяся работа изменилась после частичного выполнения
- **WHEN** после завершения части работы нужен другой порядок дальнейших действий
- **THEN** оставшиеся локальные действия обновляются в exact operation document,
  HANDOFF остаётся router, подтверждённые факты сохраняются, а в task Milestone
  log добавляется запись только при новой попытке или значимом переходе

#### Scenario: Definition of done изменился
- **WHEN** согласованное изменение затрагивает стабильный контракт задачи
- **THEN** `task.md` получает новую contract revision, а относящееся к прежней
  revision evidence сохраняется, но не доказывает новую revision

### Requirement: Review receipt является общей записью перехода
После удаления `handoff.md` задачи единственной общей записью принятого или
отклонённого перехода SHALL служить review receipt. Для каждой попытки
внутреннего ревью или ревью перехода USW MUST создавать новую запись,
принадлежащую рецензенту, под настроенным корнем рецензий, по умолчанию
`usw/reviews/<subject-type>/<subject-path>/<review-id>.md`.
USW MUST NOT изменять или удалять прежние записи.

#### Scenario: Reviewer принимает переход
- **WHEN** receiver принимает кандидата для следующей ответственности
- **THEN** создаётся новый accepted receipt с точным contract, source и evidence
  identity, после чего ответственность переходит receiver

#### Scenario: Internal review фиксирует решение без перехода
- **WHEN** reviewer завершает internal review результата текущей роли
- **THEN** receipt содержит `gate: internal` и owner role без sender/receiver, а
  ответственность не меняется

#### Scenario: Planning artifact изменился после review
- **WHEN** proposal, spec, design, task или evidence content отличается от
  reviewed artifact identity в accepted receipt
- **THEN** receipt остаётся immutable, но не разрешает следующий переход даже
  при неизменном product source ID

#### Scenario: Legacy task проходит human review
- **WHEN** reviewer проверяет legacy task без v1 Contract revision и evidence IDs
- **THEN** receipt фиксирует `Artifact model: legacy`, digest `task.md` и ссылки
  на фактически наблюдавшуюся verification без создания v1 evidence задним числом

#### Scenario: Кандидат изменился после review
- **WHEN** source или reviewed artifact identity изменились после accepted receipt
- **THEN** прежний receipt остаётся неизменным, но не разрешает новый переход, и
  применимый gate выполняется новой попыткой

### Requirement: Первое включение модели не мигрирует legacy evidence
При первом включении execution-artifact templates USW SHALL явно пометить все
существующие leaf tasks active change как `Artifact model: legacy` и MUST NOT
создавать для них v1 evidence, Contract revision или Milestone log задним
числом. `tasks.md` MUST содержать activation task ID `2.1` и исчерпывающий legacy
allowlist. После завершения 2.1 allowlist MUST быть immutable; task ID вне списка
MUST использовать `Artifact model: v1`, а новая legacy entry MUST отклоняться.

#### Scenario: Ранняя задача уже существует
- **WHEN** 2.1 обнаруживает task, созданную до появления v1 templates
- **THEN** она получает явную legacy classification без backfilled evidence и
  продолжает использовать сохранённый legacy completion contract

#### Scenario: Новая задача создаётся после 2.1
- **WHEN** planning создаёт следующую granular task после завершения 2.1
- **THEN** template маркирует её `Artifact model: v1`, а validator применяет все
  v1 contract, evidence и completion invariants

#### Scenario: Новая задача пытается объявить legacy model
- **WHEN** task ID отсутствует в frozen legacy allowlist, но `task.md` объявляет
  `Artifact model: legacy`
- **THEN** validator отклоняет task и не позволяет обойти v1 evidence invariants

### Requirement: Автор проверяет v1 evidence до передачи

Для передачи собственного `v1` evidence с определённым парсером получателя
автор MUST проверить итоговые байты этим парсером до передачи. Автор MUST
передать версию как готовую только если проверка подтвердила схему и для каждого
ожидаемого evidence ID однозначно подтвердила текущие `Source identity`,
`Contract revision` и допустимый `Result`. Парсер, его редакция и ожидаемый
набор MUST быть заданы в основании передачи до разбора.

#### Scenario: Весь ожидаемый набор соответствует схеме
- **WHEN** действующий парсер принимает точную версию evidence и автор подтверждает все ожидаемые ID, текущие identities и допустимые результаты
- **THEN** эта версия проходит проверку автора перед передачей, после которой получатель самостоятельно проверяет переход

#### Scenario: Недопустимый результат или неполный набор
- **WHEN** действующий парсер отклоняет строку с `exit 0` в `Result` либо проверка не подтверждает хотя бы один ожидаемый ID с текущими identities и допустимым результатом
- **THEN** автор не передаёт эту версию evidence как готовую

### Requirement: Восстановление не зависит от дополнительных файлов задачи
Восстановление текстовой операции MUST следовать `live-operation-state`.
На уровне задачи `plan.md` и `handoff.md` MUST NOT быть обязательными или
каноническими артефактами процесса.

#### Scenario: Задача приостановлена без отдельного плана
- **WHEN** у задачи нет `plan.md` и `handoff.md`, а состояние операции сохранено
- **THEN** отсутствие этих файлов не препятствует восстановлению операции

### Requirement: Модель задачи определяет состав контракта
Для модели `V1` файл `task.md` MUST содержать разделы Result, Scope,
Non-scope, References, Dependencies, Definition of done, Verification,
Contract revision и Milestone log. Ранее созданная задача `legacy` MAY
сохранять прежний контракт. USW MUST NOT дополнять его задним числом
доказательствами проверок, которых не было.

#### Scenario: У задачи v1 отсутствует раздел
- **WHEN** в `task.md` новой задачи нет Non-scope
- **THEN** контракт считается неполным, даже если описание результата уже есть

### Requirement: Журнал попыток отделён от редакции контракта
Редакция или хеш контракта MUST определяться только его стабильной частью
без изменяемого Milestone log. Журнал MUST фиксировать границы попыток
и значимые переходы в таблице `Attempt | Trigger | Contract | Source | Outcome | References`.
Журнал MUST NOT перечислять каждую команду или вызов инструмента.

#### Scenario: Попытка повторена при прежнем контракте
- **WHEN** в журнал добавлена строка о повторной попытке без изменения стабильных разделов
- **THEN** редакция и хеш контракта остаются прежними

### Requirement: Актуальность доказательств v1 зависит от двух идентификаторов
USW MUST сверять редакцию контракта и идентификатор исходников каждой
неизменяемой записи с текущими значениями задачи. Смена любого из них
MUST делать устаревшими все доказательства Development и Testing задачи.
Частичный анализ зависимостей MUST NOT сохранять актуальность отдельных
записей. Устаревание не требует и не разрешает переписывать записи другой роли.

#### Scenario: Меняется только контракт
- **WHEN** редакция контракта задачи v1 изменилась при неизменных исходниках
- **THEN** ни одна из прежних записей обеих ролей не подтверждает новую редакцию

### Requirement: Манифест охватывает текущее дерево продукта
Манифест v1 MUST включать все отслеживаемые файлы продукта с учётом
индексированных и неиндексированных правок и все видимые Git неотслеживаемые
файлы продукта. USW MUST исключать удалённые файлы, игнорируемые Git
неотслеживаемые файлы, `.git`, `.usw` и настроенные корни артефактов,
уточнений (refinement), flow и рецензий.

#### Scenario: После индексации была ещё одна правка
- **WHEN** отслеживаемый файл изменён в рабочем каталоге после добавления в индекс
- **THEN** в манифест попадает версия из рабочего каталога с последней правкой

### Requirement: Пути манифеста образуют однозначную последовательность
Манифест MUST начинаться с ASCII `USW-SOURCE-V1\0`. Каждый путь MUST быть
относительным к проекту, в UTF-8 NFC с разделителем `/`, без пустых сегментов,
`.` и `..`. Абсолютные пути и совпадения после нормализации MUST отклоняться.
Записи MUST сортироваться по беззнаковым байтам путей.

#### Scenario: Два пути совпали после приведения к NFC
- **WHEN** разные имена в рабочем каталоге дают один путь после нормализации
- **THEN** манифест отклоняется без выбора одного из файлов

### Requirement: Кодирование записи манифеста сохраняет тип и исходные байты
Запись MUST кодироваться как
`uint32be(path_byte_length) + path_bytes + kind_byte +
uint64be(payload_byte_length) + sha256(payload)_raw_32_bytes`.
Для обычного файла тип MUST быть `f` без признака исполнения и `x` с ним,
а данные — исходными байтами файла без нормализации концов строк.
Для символической ссылки тип MUST быть `l`, а данные — исходными байтами
пути назначения ссылки без чтения целевого объекта.

#### Scenario: Изменился только признак исполнения файла
- **WHEN** обычный файл с прежними байтами стал исполняемым
- **THEN** в его записи тип меняется с `f` на `x`, меняется и идентификатор исходников

### Requirement: Рецензия связывает решение с проверенными артефактами
Рецензия MUST содержать gate, роль владельца, идентификатор предмета,
проверенный объём, предыдущую попытку или рецензию, рецензента, вердикт,
отметку времени, ссылки на замечания и отсортированные идентификаторы
проверенных артефактов. Каждый идентификатор MUST содержать канонический
путь относительно проекта и SHA-256 исходных байтов артефакта. Рецензия
MUST ссылаться на канонические артефакты без копирования содержимого.

#### Scenario: Проверены документы в разных каталогах
- **WHEN** проверены два файла с одинаковым именем и разными путями
- **THEN** рецензия содержит оба пути и соответствующие хеши в упорядоченном списке

### Requirement: Поля рецензии зависят от модели задачи
Для `Artifact model: v1` рецензия MUST включать редакцию контракта,
идентификатор исходников продукта и ID доказательств. Для
`Artifact model: legacy` обязательны хеш `task.md` как идентификатор контракта
и ссылки на фактически наблюдавшиеся проверки. Для legacy USW MUST NOT требовать
или добавлять задним числом редакцию контракта v1 и ID доказательств.
Вне задач эти поля MUST зависеть от проверяемого объёма.

#### Scenario: У рецензии задачи v1 нет ссылок на доказательства
- **WHEN** указаны редакция контракта и идентификатор исходников, но пропущены ID доказательств
- **THEN** рецензия задачи v1 неполна

### Requirement: Вид ревью определяет участников перехода
Валидатор MUST применять правила по полю gate. Для `gate: transition`
рецензия MUST дополнительно указывать отправителя и получателя. Для
`gate: internal` рецензия MUST NOT требовать или моделировать отправителя
и получателя, ответственность остаётся у текущей роли владельца.

#### Scenario: Получатель перехода не указан
- **WHEN** у записи перехода есть отправитель, но отсутствует получатель
- **THEN** валидатор отклоняет запись с `gate: transition`

### Requirement: Тип предмета ревью определяет его путь
Для уточнения USW MUST использовать `refinement/<refinement-id>`, для
изменения — `change/<change-id>`, для задачи — `task/<change-id>/<task-id>`.
Валидатор MUST отклонять недопустимые сегменты пути и подтверждать отсутствие
совпадений путей между типами предмета.

#### Scenario: Уточнение и изменение имеют одинаковый ID
- **WHEN** идентификаторы уточнения и изменения совпадают
- **THEN** их пути различаются по типу и рецензии не пересекаются
