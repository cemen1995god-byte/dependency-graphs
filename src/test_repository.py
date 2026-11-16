"""Модуль тестового репозитория с графом из файла."""

import os
from typing import Callable, Dict, List, Optional, Tuple
COMMENT_PREFIX = "#"
FIELD_SEPARATOR = " "
ROOT_PACKAGE_INDEX = 0
DEPENDENCIES_INDEX = 1
NO_DEPENDENCIES: List[str] = []
TestGraph = Dict[str, List[str]]
DependencyFetcher = Callable[[str], List[str]]


def parse_line(
    line: str,
) -> Tuple[Optional[str], Optional[List[str]]]:
    """Разбирает строку описания графа.
    Args:
        line: Строка из файла.
    Returns:
        Кортеж (пакет, зависимости) или (None, None).
    """
    stripped = line.strip()
    if not stripped or stripped.startswith(COMMENT_PREFIX):
        return None, None
    parts = stripped.split(FIELD_SEPARATOR)
    package = parts[ROOT_PACKAGE_INDEX]
    dependencies = parts[DEPENDENCIES_INDEX:]
    return package, dependencies


def load_test_graph(path: str) -> TestGraph:
    """Загружает граф из текстового файла.
    Args:
        path: Путь к файлу описания графа.
    Returns:
        Словарь: пакет -> список зависимостей.
    Raises:
        FileNotFoundError: Если файл не найден.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Файл тестового графа не найден: {path}"
        )

    graph: TestGraph = {}
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            package, deps = parse_line(line)
            if package is not None:
                graph[package] = deps or NO_DEPENDENCIES
    return graph


def create_test_fetcher(
    graph: TestGraph,
) -> DependencyFetcher:
    """Создаёт функцию-получатель зависимостей.
    Args:
        graph: Словарь с описанием графа.
    Returns:
        Функция, возвращающая список зависимостей.
    """
    def fetcher(package: str) -> List[str]:
        """Возвращает зависимости пакета.
        Args:
            package: Имя пакета.
        Returns:
            Список зависимостей (пустой, если нет).
        """
        return graph.get(package, NO_DEPENDENCIES)
    return fetcher
