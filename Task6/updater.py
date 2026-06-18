#!/usr/bin/env python3
import os
import sys
import json
import logging
import time
import re
import random
from pathlib import Path
from datetime import datetime
import requests

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from remove_entities import mask_text

# ========== НАСТРОЙКИ СТРОГИХ АБСОЛЮТНЫХ ПУТЕЙ ==========
# Фиксируем абсолютный путь к корню скрипта, чтобы избежать создания папок-матрешек
BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"
FAISS_INDEX_DIR = BASE_DIR / "faiss_index"
LOGS_DIR = BASE_DIR / "logs"
TERMS_MAP_FILE = BASE_DIR / "terms_map.json"

UPDATE_INTERVAL_MINUTES = 2
SWAPI_API_URL = "https://swapi.py4e.com/api/"
# Пример запроса: https://swapi.py4e.com/api/planets/3/

# ========== НАСТРОЙКА ЛОГИРОВАНИЯ ==========
LOGS_DIR.mkdir(exist_ok=True)
KNOWLEDGE_BASE_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOGS_DIR / "updater.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("updater")

# ========== ЭМБЕДДИНГИ ==========
# База знаний (36 файлов), оригинальная модель all-MiniLM-L6-v2
# не сможет найти ответы написана на русском. Для решения вопроса нужно заменить её на мультиязычную:
# "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
logger.info("Загрузка модели эмбеддингов...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


# ========== ФУНКЦИЯ ЗАГРУЗКИ СЛОВАРЯ ТЕРМИНОВ ==========
def load_terms_map():
    """Загружает словарь терминов из terms_map.json."""
    if TERMS_MAP_FILE.exists():
        try:
            with open(TERMS_MAP_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Ошибка загрузки terms_map.json: {e}")
            return {}
    return {}


def mask_text(text: str, real_name: str) -> str:
    """
    Шифрует текст, заменяя реальные имена на вымышленные.
    Если словарь терминов не найден, возвращает оригинальный текст.
    """
    terms_map = load_terms_map()
    if not terms_map:
        return text

    # Заменяем только если есть соответствие
    for real, fake in terms_map.items():
        if real in text:
            text = text.replace(real, fake)

    return text


def fetch_new_articles():
    """Скачивает случайные структурированные данные из SWAPI и шифрует их."""
    logger.info("=== ЗАГРУЗКА СТАТЕЙ ИЗ SWAPI ===")
    resources = ["people", "planets", "starships", "vehicles", "species"]

    # Загружаем словарь терминов один раз для всего цикла
    terms_map = load_terms_map()

    for _ in range(2):
        resource = random.choice(resources)
        entity_id = random.randint(1, 85)
        url = f"{SWAPI_API_URL}{resource}/{entity_id}/"

        try:
            resp = requests.get(url, timeout=15)
            if resp.status_code == 404:
                #  Выводим в лог, чтобы видеть живой перебор базы на экране
                logger.info(f"Запрос по ID {entity_id} ({resource}) вернул 404. База ищет дальше...")
                logger.info(f"> URL Запроса  {url} ")
                continue
            resp.raise_for_status()
            data = resp.json()

            real_name = data.get("name") or data.get("title")
            if not real_name:
                continue

            # Собираем сырой текст лора
            content_lines = [
                f"Title: {real_name}",
                f"Category: {resource}",
                f"Source: {url}",
                f"Fetched: {datetime.now().isoformat()}\n"
            ]

            ignored_keys = ["name", "url", "edited", "created", "films", "species",
                           "vehicles", "starships", "characters", "planets",
                           "residents", "pilots"]

            for key, value in data.items():
                if key not in ignored_keys and value:
                    readable_key = key.replace("_", " ").capitalize()
                    content_lines.append(f"{readable_key}: {value}")

            raw_content = "\n".join(content_lines)

            # Пропускаем текст через динамический шифратор терминов
            final_content = mask_text(raw_content, real_name)

            # Получаем зашифрованное имя для файла
            fake_name = terms_map.get(real_name, real_name)
            safe_title = re.sub(r'[<>:"/\\|?*]', '_', fake_name)
            filename = safe_title.replace(" ", "_") + ".md"
            filepath = KNOWLEDGE_BASE_DIR / filename

            if filepath.exists():
                logger.info(f"Файл {filename} уже существует")
                continue

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(final_content)

            logger.info(f"Шифрованная статья сохранена: {filepath.name}")
            time.sleep(1)

        except Exception as e:
            logger.error(f"Ошибка при получении данных из SWAPI ({url}): {e}")


def rebuild_index():
    """Перестраивает FAISS индекс на основе всех файлов базы знаний."""
    logger.info("=== ПЕРЕИНДЕКСАЦИЯ ===")
    all_chunks = []
    files_processed = 0
    exclude_patterns = ['user_talk', 'category_', 'file_', 'template_', 'wookieepedia_']

    # Читаем абсолютно все файлы: .txt и .md
    file_paths = []
    for ext in ["**/*.txt", "**/*.md"]:
        file_paths.extend(KNOWLEDGE_BASE_DIR.glob(ext))

    for file_path in file_paths:
        skip = False
        for pattern in exclude_patterns:
            if pattern in str(file_path).lower():
                skip = True
                break
        if skip:
            continue

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            if len(content.strip()) < 100:
                logger.debug(f"Файл слишком короткий: {file_path}")
                continue

            loader = TextLoader(str(file_path), encoding="utf-8")
            docs = loader.load()

            # Увеличенный размер чанка для сохранения семантического контекста
            splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
            chunks = splitter.split_documents(docs)

            for chunk in chunks:
                chunk.metadata["source"] = str(file_path.name)
            all_chunks.extend(chunks)
            files_processed += 1

        except Exception as e:
            logger.error(f"Ошибка загрузки {file_path}: {e}")

    if not all_chunks:
        logger.warning("Нет качественных чанков для индексации")
        return

    # Инициализируем векторную базу данных и сохраняем
    try:
        vectorstore = FAISS.from_documents(all_chunks, embeddings)
        vectorstore.save_local(str(FAISS_INDEX_DIR))
        logger.info(f"Индекс перестроен: {len(all_chunks)} чанков, {files_processed} файлов")
    except Exception as e:
        logger.error(f"Критическая ошибка сохранения FAISS: {e}")


def cleanup_old_articles():
    """Удаляет старые служебные файлы, если они затесались в систему."""
    deleted = 0
    for ext in ["*.txt", "*.md"]:
        for file_path in KNOWLEDGE_BASE_DIR.glob(ext):
            skip_patterns = ['user_talk', 'category_', 'file_', 'template_', 'wookieepedia_']
            for pattern in skip_patterns:
                if pattern in str(file_path).lower():
                    file_path.unlink()
                    deleted += 1
                    break
    if deleted:
        logger.info(f"Удалено {deleted} служебных файлов")


def run():
    logger.info("Updater запущен")
    cleanup_old_articles()

    while True:
        start_time = datetime.now()
        logger.info("=== ЦИКЛ ОБНОВЛЕНИЯ ===")

        try:
            fetch_new_articles()
            rebuild_index()
            duration = (datetime.now() - start_time).total_seconds()
            logger.info(f"=== ЦИКЛ ЗАВЕРШЁН за {duration:.2f} сек ===")
        except Exception as e:
            logger.error(f"Ошибка в цикле обновления: {e}")

        logger.info(f"Ожидание {UPDATE_INTERVAL_MINUTES} мин.")
        time.sleep(UPDATE_INTERVAL_MINUTES * 60)


if __name__ == "__main__":
    run()