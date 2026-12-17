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
.\run.bat --test --repo examples/graph.json --package A --version 1 --depth 1
.\run.bat --test --repo examples/graph.json --package A --version 1 --depth 3
.\run.bat --test --repo examples/cycle.json --package A --version 1 --depth 8
~~~

В первом случае видны B и C, во втором добавляются общий D и лист E.
В третьем сохраняется цикл A → B → C → A, программа завершает работу.

## Обратные зависимости

--reverse разворачивает все связи перед тем же BFS. Стрелка теперь
указывает на пакет, использующий текущий. Совместим с --direct.

~~~powershell
.\run.bat --test --repo examples/graph.json --package D --version 1 --reverse
.\run.bat --test --repo examples/graph.json --package F --version 1 --reverse
.\run.bat --test --repo examples/cycle.json --package A --version 1 --reverse --depth 4
~~~

Для D первый уровень содержит B и C, второй содержит A.
У F нет связей. Обратный цикл проходит через C и B.
