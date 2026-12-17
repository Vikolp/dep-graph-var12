# Граф зависимостей Ubuntu · Вариант 12

Практическая работа №2 по конфигурационному управлению.
Python 3.10+ без внешних зависимостей. Сборка не требуется.
Все команды выполняются из корня проекта в PowerShell.

~~~powershell
.\run.bat --package hello --version 2.10-3build1 --depth 1
py -3 -m unittest discover -s tests -v
~~~

Параметры --package и --version задают имя и точную версию.
--repo задаёт URL индекса Packages (по умолчанию Ubuntu Noble main amd64)
или путь к JSON при --test. Флаг --ascii включает дерево.
Глубина --depth от 0 до 500, по умолчанию 2. Корень имеет глубину 0.
Флаги указываются без значений.

Каждая следующая команда должна завершиться ошибкой параметра.

~~~powershell
.\run.bat --package ! --version 1
.\run.bat --package hello --version 1 --repo xyz
.\run.bat --package hello --version 1 --test=no
.\run.bat --package hello --version xyz
.\run.bat --package hello --version 1 --ascii=no
.\run.bat --package hello --version 1 --depth -1
~~~

## Получение данных

--config печатает параметры без загрузки. --direct выводит прямые
зависимости независимо от глубины. Первый сетевой запуск сохраняет
индекс в .cache. Добавьте --offline для повторного запуска без сети.
Обычный запуск обновляет копию. Поддерживаются Packages, .gz и .xz.
Для своего зеркала укажите полный URL файла через --repo.

~~~powershell
.\run.bat --package nano --version 7.2-2build1 --direct
~~~

Учитываются Pre-Depends и Depends, включая все альтернативы через |.
Это граф возможных связей. Ограничения версий зависимостей и архитектурные
суффиксы отбрасываются. Для остальных пакетов берётся первая запись индекса.
Виртуальные имена и пакеты вне индекса остаются листьями.

## Рекурсивный обход в ширину

JSON задаёт для каждого имени список зависимостей. Имена состоят из
заглавных латинских букв. У листьев список пуст. Версия всех пакетов равна 1.
Каждый вызов BFS обрабатывает один уровень. Повторные рёбра сохраняются,
но узел попадает в очередь один раз. На предельной глубине обход прекращается.

~~~powershell
.\run.bat --test --repo examples/graph.json --package A --version 1 --depth 1 --ascii
.\run.bat --test --repo examples/graph.json --package A --version 1 --depth 3 --ascii
.\run.bat --test --repo examples/cycle.json --package A --version 1 --depth 8 --ascii
~~~

В первом случае видны B и C, во втором добавляются общий D и лист E.
В третьем сохраняется цикл A → B → C → A, программа завершает работу.

## Обратные зависимости

--reverse разворачивает все связи перед тем же BFS. Стрелка теперь
указывает на пакет, использующий текущий. Совместим с --direct.

~~~powershell
.\run.bat --test --repo examples/graph.json --package D --version 1 --reverse --ascii
.\run.bat --test --repo examples/graph.json --package F --version 1 --reverse --ascii
.\run.bat --test --repo examples/cycle.json --package A --version 1 --reverse --depth 4 --ascii
~~~

Для D первый уровень содержит B и C, второй содержит A.
У F нет связей. Обратный цикл проходит через C и B.

## Визуализация и сравнение с Ubuntu

После обхода в out появляются исходник PlantUML (.puml) и изображение
(.svg). Оба строятся из одних и тех же связей. SVG рисуется средствами
Python и открывается в программе по умолчанию. Java и Graphviz не нужны.
Флаг --no-open отключает открытие. Повторный запуск для того же пакета
и направления заменяет предыдущие файлы. В больших графах стрелки могут
пересекаться. Для первого просмотра удобно ограничить глубину до 1 или 2.

~~~powershell
.\run.bat --package hello --version 2.10-3build1 --depth 1 --ascii
.\run.bat --package nano --version 7.2-2build1 --depth 1 --ascii
.\run.bat --package gzip --version 1.12-1ubuntu3 --depth 1 --ascii
Get-Content .\out\graph-gzip.puml
~~~

Проверка на индексе Ubuntu 24.04 noble/main amd64 без обновлений.
Для независимого сравнения в Linux использованы команды APT с тем же
индексом. В самой программе APT не вызывается.

~~~bash
apt-cache depends --important hello nano gzip
apt-cache dotty -o APT::Cache::GivenOnly=true hello nano gzip
~~~

| Пакет | Совпадающие обязательные связи | Дополнительные стрелки dotty |
|---|---|---|
| hello | libc6 | hello-traditional, hello-debhelper |
| nano | libc6, libncursesw6, libtinfo6 | pico, nano-tiny |
| gzip | libc6, dpkg, install-info | zutils |

Дополнительные стрелки отражают несовместимость (Conflicts и Breaks).
Программа их пропускает. У gzip пакет libc6 указан в Pre-Depends,
а dpkg и install-info являются альтернативами. В дереве показаны обе
возможности. Знак | в поле Depends означает, что достаточно одной из них.

## Порядок демонстрации в Windows 11

Откройте PowerShell в папке проекта. Нужны Python 3.10+ с командой py
и Git для просмотра истории. Перед занятием запустите пример с nano
из раздела получения данных с интернетом. Не удаляйте папку .cache.

~~~powershell
py -3 --version
git log --reverse --oneline
.\run.bat --help
.\run.bat --package hello --version 2.10-3build1 --config
.\run.bat --package nano --version 7.2-2build1 --direct --offline
.\run.bat --test --repo examples/cycle.json --package A --version 1 --depth 5 --ascii
.\run.bat --test --repo examples/graph.json --package D --version 1 --reverse --ascii
.\run.bat --package gzip --version 1.12-1ubuntu3 --depth 1 --ascii --offline
py -3 -m unittest discover -s tests -v
~~~

В дереве пометка «цикл» означает возврат к предку, а «повтор» указывает
на узел, который раскрывается в другой ветви. Чтобы показать изменение
глубины, повторите пример с циклом при --depth 1. Останется только A → B.
При --depth 0 останется один A.
