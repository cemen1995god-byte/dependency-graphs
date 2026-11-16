"""Модуль сбора зависимостей из Maven-репозитория."""

import urllib.error
import urllib.request
import xml.etree.ElementTree as element_tree
from typing import Dict, List, Tuple
from src.errors import RepositoryError

MAVEN_METADATA_FILE = "maven-metadata.xml"
POM_FILE = "pom.xml"
NAMESPACE = "{http://maven.apache.org/POM/4.0.0}"
GROUP_ARTIFACT_SEPARATOR = ":"
DOT = "."
SLASH = "/"
VERSIONING_TAG = "versioning"
LATEST_TAG = "latest"
DEPENDENCIES_TAG = "dependencies"
DEPENDENCY_TAG = "dependency"
GROUP_ID_TAG = "groupId"
ARTIFACT_ID_TAG = "artifactId"
VERSION_TAG = "version"
UNKNOWN_VERSION = "unknown"
PACKAGE_PARTS_COUNT = 2
EMPTY_LIST: List[str] = []


def build_package_path(
    group_id: str, artifact_id: str
) -> str:
    """Собирает путь к пакету в репозитории.
    Args:
        group_id: Group ID пакета.
        artifact_id: Artifact ID пакета.
    Returns:
        Путь вида 'org/springframework/spring-core'.
    """
    group_path = group_id.replace(DOT, SLASH)
    return f"{group_path}{SLASH}{artifact_id}"


def fetch_xml(url: str, error_message: str) -> bytes:
    """Загружает XML-файл по URL.
    Args:
        url: Адрес файла.
        error_message: Текст ошибки при сбое.
    Returns:
        Байты XML-документа.
    Raises:
        RepositoryError: Если загрузка не удалась.
    """
    try:
        with urllib.request.urlopen(url) as response:
            return response.read()
    except urllib.error.URLError as error:
        raise RepositoryError(
            f"{error_message}: {error}"
        ) from error


def get_latest_version(
    repository_url: str,
    group_id: str,
    artifact_id: str,
) -> str:
    """Получает последнюю версию пакета.
    Args:
        repository_url: URL Maven-репозитория.
        group_id: Group ID пакета.
        artifact_id: Artifact ID пакета.
    Returns:
        Номер последней версии.
    Raises:
        RepositoryError: Если метаданные недоступны.
    """
    package_path = build_package_path(group_id, artifact_id)
    base = repository_url.rstrip(SLASH)
    metadata_url = (
        f"{base}{SLASH}{package_path}"
        f"{SLASH}{MAVEN_METADATA_FILE}"
    )
    xml_data = fetch_xml(metadata_url, "Метаданные недоступны")
    root = element_tree.fromstring(xml_data)
    versioning = root.find(f"{NAMESPACE}{VERSIONING_TAG}")
    if versioning is None:
        raise RepositoryError("Нет секции versioning")
    latest = versioning.find(f"{NAMESPACE}{LATEST_TAG}")
    if latest is None or not latest.text:
        raise RepositoryError("Нет последней версии")
    return latest.text


def extract_dependency(
    element,
) -> Dict[str, str]:
    """Извлекает зависимость из XML-элемента.
    Args:
        element: XML-элемент dependency.
    Returns:
        Словарь с groupId, artifactId, version.
    """
    group = element.find(f"{NAMESPACE}{GROUP_ID_TAG}")
    artifact = element.find(f"{NAMESPACE}{ARTIFACT_ID_TAG}")
    version = element.find(f"{NAMESPACE}{VERSION_TAG}")
    return {
        GROUP_ID_TAG: group.text or "",
        ARTIFACT_ID_TAG: artifact.text or "",
        VERSION_TAG: version.text if version is not None
        else UNKNOWN_VERSION,
    }


def collect_dependencies(
    root,
) -> List[Dict[str, str]]:
    """Собирает список зависимостей из корня pom.xml.
    Args:
        root: Корневой XML-элемент.
    Returns:
        Список словарей с зависимостями.
    """
    deps_elem = root.find(f"{NAMESPACE}{DEPENDENCIES_TAG}")
    if deps_elem is None:
        return EMPTY_LIST
    result: List[Dict[str, str]] = []
    for dep in deps_elem.findall(
        f"{NAMESPACE}{DEPENDENCY_TAG}"
    ):
        item = extract_dependency(dep)
        if item[GROUP_ID_TAG] and item[ARTIFACT_ID_TAG]:
            result.append(item)
    return result


def get_dependencies(
    repository_url: str,
    group_id: str,
    artifact_id: str,
    version: str,
) -> List[Dict[str, str]]:
    """Получает прямые зависимости из pom.xml.
    Args:
        repository_url: URL Maven-репозитория.
        group_id: Group ID пакета.
        artifact_id: Artifact ID пакета.
        version: Версия пакета.
    Returns:
        Список словарей с зависимостями.
    Raises:
        RepositoryError: Если pom.xml недоступен.
    """
    package_path = build_package_path(group_id, artifact_id)
    base = repository_url.rstrip(SLASH)
    pom_url = (
        f"{base}{SLASH}{package_path}"
        f"{SLASH}{version}{SLASH}{POM_FILE}"
    )
    xml_data = fetch_xml(pom_url, "pom.xml недоступен")
    root = element_tree.fromstring(xml_data)
    return collect_dependencies(root)


def parse_package_name(
    package_name: str,
) -> Tuple[str, str]:
    """Разбирает имя пакета groupId:artifactId.
    Args:
        package_name: Строка вида 'groupId:artifactId'
    Returns:
        Кортеж (group_id, artifact_id).
    Raises:
        RepositoryError: Если формат некорректен.
    """
    parts = package_name.split(GROUP_ARTIFACT_SEPARATOR)
    if len(parts) != PACKAGE_PARTS_COUNT:
        raise RepositoryError(
            f"Некорректный формат: {package_name}"
        )
    if not parts[0] or not parts[1]:
        raise RepositoryError(
            f"Пустые поля в: {package_name}"
        )
    return parts[0], parts[1]


def collect_direct_dependencies(
    repository_url: str, package_name: str
) -> List[Dict[str, str]]:
    """Собирает прямые зависимости пакета.
    Args:
        repository_url: URL Maven-репозитория.
        package_name: Имя пакета groupId:artifactId.
    Returns:
        Список словарей с зависимостями.
    """
    group_id, artifact_id = parse_package_name(package_name)
    version = get_latest_version(
        repository_url, group_id, artifact_id
    )
    return get_dependencies(
        repository_url, group_id, artifact_id, version
    )
