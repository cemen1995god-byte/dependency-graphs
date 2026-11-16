"""Модуль загрузки и валидации конфигурации."""

import json
import os
from typing import Any, Dict
from src.errors import (
    ConfigError,
    DepthError,
    PackageNotFoundError,
    RepositoryError,
)
DEFAULT_REPOSITORY_URL = "https://repo1.maven.org/maven2"
DEFAULT_OUTPUT_FILE = "graph.png"
DEFAULT_MAX_DEPTH = 5
MIN_DEPTH_VALUE = 1
REQUIRED_PACKAGE_KEYS = ("package_name",)


def load_config(path: str) -> Dict[str, Any]:
    """Загружает конфигурацию из JSON-файла.
    Args:
        path: Путь к JSON-файлу.
    Returns:
        Словарь с параметрами.
    Raises:
        FileNotFoundError: Если файл не найден.
        ConfigError: Если JSON некорректен.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Файл конфигурации не найден: {path}"
        )
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as error:
        raise ConfigError(
            f"Некорректный JSON: {error}"
        ) from error


def _validate_package(
    config: Dict[str, Any]
) -> str:
    """Проверяет имя пакета.
    Args:
        config: Исходный словарь.
    Returns:
        Строка с именем пакета.
    Raises:
        PackageNotFoundError: Если параметр некорректен.
    """
    package_name = config.get("package_name")
    if not isinstance(package_name, str):
        raise PackageNotFoundError(
            "package_name должен быть строкой"
        )
    if not package_name.strip():
        raise PackageNotFoundError(
            "package_name не может быть пустым"
        )
    return package_name


def _validate_repository_url(
    config: Dict[str, Any]
) -> str:
    """Проверяет URL репозитория.
    Args:
        config: Исходный словарь.
    Returns:
        Строка с URL.
    Raises:
        RepositoryError: Если параметр некорректен.
    """
    url = config.get("repository_url", DEFAULT_REPOSITORY_URL)
    if not isinstance(url, str):
        raise RepositoryError(
            "repository_url должен быть строкой"
        )
    return url


def _validate_test_mode(
    config: Dict[str, Any]
) -> Dict[str, Any]:
    """Проверяет режим тестирования.
    Args:
        config: Исходный словарь.
    Returns:
        Словарь с test_mode и test_file_path.
    Raises:
        ConfigError: Если test_mode не булевый.
        RepositoryError: Если нет test_file_path.
    """
    test_mode = config.get("test_mode", False)
    if not isinstance(test_mode, bool):
        raise ConfigError(
            "test_mode должен быть булевым"
        )
    result: Dict[str, Any] = {"test_mode": test_mode}
    if not test_mode:
        result["test_file_path"] = None
        return result
    path = config.get("test_file_path")
    if not isinstance(path, str) or not path:
        raise RepositoryError(
            "test_file_path обязателен в тестовом режиме"
        )
    result["test_file_path"] = path
    return result


def _validate_output_file(
    config: Dict[str, Any]
) -> str:
    """Проверяет имя выходного файла.
    Args:
        config: Исходный словарь.
    Returns:
        Строка с именем файла.
    Raises:
        ConfigError: Если параметр некорректен.
    """
    output = config.get("output_file", DEFAULT_OUTPUT_FILE)
    if not isinstance(output, str):
        raise ConfigError(
            "output_file должен быть строкой"
        )
    return output


def _validate_depth(
    config: Dict[str, Any]
) -> int:
    """Проверяет максимальную глубину.
    Args:
        config: Исходный словарь.
    Returns:
        Целое число глубины.
    Raises:
        DepthError: Если параметр некорректен.
    """
    depth = config.get("max_depth", DEFAULT_MAX_DEPTH)
    if not isinstance(depth, int):
        raise DepthError("max_depth должен быть целым")
    if depth < MIN_DEPTH_VALUE:
        raise DepthError(
            f"max_depth должен быть >= {MIN_DEPTH_VALUE}"
        )
    return depth


def validate_config(
    config: Dict[str, Any]
) -> Dict[str, Any]:
    """Проверяет все параметры конфигурации.
    Args:
        config: Исходный словарь.
    Returns:
        Словарь с проверенными значениями.
    Raises:
        ConfigError: При любой ошибке валидации.
    """
    validated: Dict[str, Any] = {
        "package_name": _validate_package(config),
        "repository_url": _validate_repository_url(config),
        "output_file": _validate_output_file(config),
        "max_depth": _validate_depth(config),
    }
    validated.update(_validate_test_mode(config))
    return validated


def print_config(config: Dict[str, Any]) -> None:
    """Выводит конфигурацию в формате ключ-значение.
    Args:
        config: Проверенная конфигурация.
    """
    print("=== Конфигурация визуализатора ===")
    for key, value in config.items():
        print(f"{key}: {value}")
    print("==================================")
