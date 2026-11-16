"""Точка входа в визуализатор графа зависимостей."""

import sys
from typing import Dict, List
from src.collector import collect_direct_dependencies
from src.config import load_config, print_config, validate_config
from src.errors import ConfigError, RepositoryError
from src.graph import DependencyGraph
from src.sorter import topological_sort
from src.test_repository import (
    create_test_fetcher,
    load_test_graph,
)


MIN_ARGS_COUNT = 2
CONFIG_PATH_INDEX = 1
FIRST_ITEM_INDEX = 1
GROUP_ID_KEY = "groupId"
ARTIFACT_ID_KEY = "artifactId"
DEPENDENCY_SEPARATOR = ":"
NO_DEPENDENCIES_MESSAGE = "Зависимости не найдены"


def get_config_path(args: List[str]) -> str:
    """Определяет путь к файлу конфигурации.
    Args:
        args: Аргументы командной строки.
    Returns:
        Путь к JSON-файлу.
    Raises:
        ConfigError: Если путь не указан.
    """
    if len(args) < MIN_ARGS_COUNT:
        raise ConfigError(
            "Использование: python -m src.main <config.json>"
        )
    return args[CONFIG_PATH_INDEX]


def _format_dependency(dep: Dict[str, str]) -> str:
    """Форматирует зависимость в строку.
    Args:
        dep: Словарь с groupId, artifactId.
    Returns:
        Строка вида 'groupId:artifactId'.
    """
    return (
        f"{dep[GROUP_ID_KEY]}"
        f"{DEPENDENCY_SEPARATOR}"
        f"{dep[ARTIFACT_ID_KEY]}"
    )


def build_real_graph(config: Dict) -> DependencyGraph:
    """Строит граф из реального Maven-репозитория.
    Args:
        config: Проверенная конфигурация.
    Returns:
        Построенный граф.
    """
    def fetcher(package: str) -> List[str]:
        deps = collect_direct_dependencies(
            config["repository_url"], package
        )
        return [_format_dependency(d) for d in deps]
    graph = DependencyGraph()
    graph.build(
        config["package_name"],
        config["max_depth"],
        fetcher,
    )
    return graph


def build_test_graph(config: Dict) -> DependencyGraph:
    """Строит граф из тестового описания.
    Args:
        config: Проверенная конфигурация.
    Returns:
        Построенный граф.
    """
    test_graph = load_test_graph(config["test_file_path"])
    fetcher = create_test_fetcher(test_graph)
    graph = DependencyGraph()
    graph.build(
        config["package_name"],
        config["max_depth"],
        fetcher,
    )
    return graph


def print_graph(graph: DependencyGraph) -> None:
    """Выводит граф на экран.
    Args:
        graph: Построенный граф.
    """
    print("\n=== Граф зависимостей ===")
    if not graph.edges:
        print(NO_DEPENDENCIES_MESSAGE)
        return
    adjacency = graph.to_dict()
    for parent in sorted(adjacency.keys()):
        children = ", ".join(adjacency[parent])
        print(f"{parent} -> {children}")
    print(f"\nВсего узлов: {len(graph.nodes)}")
    print(f"Всего рёбер: {len(graph.edges)}")


def print_load_order(graph: DependencyGraph) -> None:
    """Выводит порядок загрузки пакетов.
    Args:
        graph: Построенный граф.
    """
    print("\n=== Порядок загрузки ===")
    order, cyclic = topological_sort(graph)
    if order:
        print("Корректный порядок:")
        for index, pkg in enumerate(order, FIRST_ITEM_INDEX):
            print(f"{index}. {pkg}")
    if cyclic:
        print("\nОбнаружены циклы:")
        for pkg in cyclic:
            print(f"  - {pkg}")


def main() -> None:
    """Запускает визуализатор графа зависимостей."""
    try:
        config_path = get_config_path(sys.argv)
        raw_config = load_config(config_path)
        config = validate_config(raw_config)
        print_config(config)

        if config["test_mode"]:
            graph = build_test_graph(config)
        else:
            graph = build_real_graph(config)
        print_graph(graph)
        print_load_order(graph)
    except FileNotFoundError as error:
        print(f"Ошибка: {error}")
        sys.exit(1)
    except ConfigError as error:
        print(f"Ошибка конфигурации: {error.message}")
        sys.exit(1)
    except RepositoryError as error:
        print(f"Ошибка репозитория: {error.message}")
        sys.exit(1)


if __name__ == "__main__":
    main()
