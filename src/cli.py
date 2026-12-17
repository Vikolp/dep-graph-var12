"""Русская справка и диагностика командной строки."""
import argparse
import re


class Parser(argparse.ArgumentParser):
    """Скрыть зависящие от языка системы сообщения argparse."""

    def format_help(self):
        return super().format_help().replace("usage:", "Запуск:")

    def error(self, message):
        flags = re.findall(r"--[\w-]+", message)
        if not re.match("[А-Я]", message):
            message = "Проверьте параметры " + " ".join(flags)
        self.exit(2, f"Ошибка: {message}. См. --help\n")


def parser_for(index):
    """Описать параметры и режимы программы."""
    parser = Parser(prog="run.bat", add_help=False, allow_abbrev=False)
    add = parser.add_argument_group("Параметры").add_argument
    add("-h", "--help", action="help", help="показать справку")
    add("--package", required=True, metavar="ИМЯ", help="имя пакета")
    add("--version", required=True, metavar="ВЕРСИЯ", help="точная версия")
    add("--repo", default=index, metavar="ИСТОЧНИК",
        help="адрес индекса Ubuntu или путь к тестовому файлу")
    add("--depth", type=int, default=2, metavar="N",
        help="глубина от 0 до 500, по умолчанию 2")
    add("--test", action="store_true", help="читать локальный JSON")
    add("--ascii", action="store_true", help="показать дерево в консоли")
    add("--config", action="store_true", help="показать настройки и выйти")
    add("--offline", action="store_true", help="читать загруженный индекс")
    add("--direct", action="store_true", help="только прямые связи")
    add("--reverse", action="store_true", help="обратные зависимости")
    add("--no-open", action="store_true", help="не открывать браузер")
    return parser
