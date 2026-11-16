"""Тесты модуля конфигурации."""

import json
import os
import tempfile
import pytest

from src.config import load_config, validate_config
from src.errors import (
    ConfigError,
    DepthError,
    PackageNotFoundError,
    RepositoryError,
)

TEST_PACKAGE_NAME = "test:pkg"
TEST_DEPTH = 2
TEST_DEPTH_VALID = 3
TEST_DEPTH_INVALID = 0
TEST_DEPTH_NEGATIVE = -1
TEST_DEPTH_DEFAULT = 5
DEFAULT_URL = "https://repo1.maven.org/maven2"
DEFAULT_OUTPUT = "graph.png"


def _write_temp_config(data: dict) -> str:
    """Создаёт временный JSON-файл с конфигурацией.
    Args:
        data: Словарь с данными.
    Returns:
        Путь к созданному файлу.
    """
    file = tempfile.NamedTemporaryFile(
        mode="w", suffix=".json",
        delete=False, encoding="utf-8"
    )
    json.dump(data, file)
    file.close()
    return file.name


def test_load_valid_config():
    """Тест загрузки валидной конфигурации."""
    path = _write_temp_config({
        "package_name": TEST_PACKAGE_NAME,
        "max_depth": TEST_DEPTH,
    })
    try:
        config = load_config(path)
        assert config["package_name"] == TEST_PACKAGE_NAME
        assert config["max_depth"] == TEST_DEPTH
    finally:
        os.unlink(path)


def test_load_missing_file():
    """Тест загрузки несуществующего файла."""
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/config.json")


def test_load_invalid_json():
    """Тест загрузки невалидного JSON."""
    file = tempfile.NamedTemporaryFile(
        mode="w", suffix=".json",
        delete=False, encoding="utf-8"
    )
    file.write("{невалидный json")
    file.close()
    try:
        with pytest.raises(ConfigError):
            load_config(file.name)
    finally:
        os.unlink(file.name)


def test_validate_missing_package():
    """Тест валидации без имени пакета."""
    with pytest.raises(PackageNotFoundError):
        validate_config({"max_depth": TEST_DEPTH_VALID})


def test_validate_empty_package():
    """Тест валидации с пустым именем пакета."""
    with pytest.raises(PackageNotFoundError):
        validate_config({"package_name": ""})


def test_validate_invalid_depth():
    """Тест валидации некорректной глубины."""
    with pytest.raises(DepthError):
        validate_config({
            "package_name": TEST_PACKAGE_NAME,
            "max_depth": TEST_DEPTH_INVALID,
        })


def test_validate_negative_depth():
    """Тест валидации отрицательной глубины."""
    with pytest.raises(DepthError):
        validate_config({
            "package_name": TEST_PACKAGE_NAME,
            "max_depth": TEST_DEPTH_NEGATIVE,
        })


def test_validate_test_mode_without_path():
    """Тест тестового режима без пути к файлу."""
    with pytest.raises(RepositoryError):
        validate_config({
            "package_name": TEST_PACKAGE_NAME,
            "test_mode": True,
        })


def test_validate_defaults():
    """Тест значений по умолчанию."""
    config = validate_config(
        {"package_name": TEST_PACKAGE_NAME}
    )
    assert config["repository_url"] == DEFAULT_URL
    assert config["output_file"] == DEFAULT_OUTPUT
    assert config["max_depth"] == TEST_DEPTH_DEFAULT
    assert config["test_mode"] is False
    assert config["test_file_path"] is None
