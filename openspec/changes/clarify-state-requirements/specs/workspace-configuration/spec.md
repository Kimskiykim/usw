## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Корни записи не пересекаются за пределами разрешённого вложения
Корни flow и рецензий MAY находиться внутри `artifacts.root`, если они
различны и не пересекаются друг с другом. Любое другое совпадение или
вложение корней записи друг в друга, а также совпадение или пересечение
с корнем проекта, `.git` либо `.usw` MUST считаться конфликтом.

#### Scenario: Общий корень попадает в локальное состояние
- **WHEN** корень общих flow находится внутри `.usw`
- **THEN** USW отклоняет конфигурацию до записи
