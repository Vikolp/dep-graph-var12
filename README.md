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
