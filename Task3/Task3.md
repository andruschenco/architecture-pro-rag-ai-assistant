## Задание 3. Создание векторного индекса базы знаний

В рамках выполнения задания создан векторный индекс на основе предварительно подготовленной базы знаний (35 документов). Использована модель эмбеддингов `all-MiniLM-L6-v2` (размерность 384), локально. Тексты разбиты на чанки по 300 символов с перекрытием 50 символов с помощью `RecursiveCharacterTextSplitter` из библиотеки LangChain. Эмбеддинги вычислены, и индекс сохранён в FAISS (файл `faiss_index` в папке `faiss_index`). Ниже представлен полный код (`build_index.py`), примеры запросов и краткая документация.

## 1. Выбранная эмбеддинг-модель

- **Название**: `all-MiniLM-L6-v2`
- **Размер эмбеддингов**: 384

## 2. Код создания индекса

Ниже представлен Python-скрипт, который:
- Загружает все Markdown-файлы из папки `knowledge_base`.
- Разбивает каждый файл на чанки (с сохранением метаданных: имя файла, номер чанка).
- Генерирует эмбеддинги с помощью `HuggingFaceEmbeddings`.
- Строит индекс FAISS и сохраняет его на диск.

```powershell
python -m venv .venv
.venv\Scripts\activate
python build_index.py
```

## 3. Результаты выполнения (в среде Python 3.11)

Результат запуска ```(.venv) PS P:\YaPracticumArc\architecture-pro-rag-ai-assistant\Task3> python build_index.py```
```
Загрузка документов...
Загружено файлов: 36
Разделение текста на чанки...
Создано чанков: 58
Создание векторного индекса...
modules.json: 100%|███████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 349/349 [00:00<00:00, 174kB/s]
config_sentence_transformers.json: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 116/116 [00:00<?, ?B/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
README.md: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 10.5k/10.5k [00:00<00:00, 10.5MB/s]
sentence_bert_config.json: 100%|███████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 53.0/53.0 [00:00<00:00, 53.0kB/s]
config.json: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 612/612 [00:00<00:00, 614kB/s]
model.safetensors: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 90.9M/90.9M [00:07<00:00, 12.1MB/s]
Loading weights: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1131.70it/s]
tokenizer_config.json: 100%|██████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 350/350 [00:00<00:00, 351kB/s]
vocab.txt: 100%|███████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 232k/232k [00:00<00:00, 4.63MB/s]
tokenizer.json: 100%|██████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 466k/466k [00:00<00:00, 19.4MB/s]
special_tokens_map.json: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 112/112 [00:00<00:00, 112kB/s]
config.json: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 190/190 [00:00<00:00, 190kB/s]
Индексация успешно завершена за 21.46 сек.
```

## 4. Пример запроса к индексу

```python
python query_index.py
```

**Пример вывода** (фрагменты):
```
(.venv) PS P:\YaPracticumArc\architecture-pro-rag-ai-assistant\Task3> python query_index.py
P:\YaPracticumArc\architecture-pro-rag-ai-assistant\Task3\query_index.py:3: DeprecationWarning: `langchain-community` is being sunset and is no longer actively maintained. See https://github.com/langchain-ai/langchain-community/issues/674 for details and migration guidance toward standalone integration packages.
  from langchain_community.embeddings import HuggingFaceEmbeddings
P:\YaPracticumArc\architecture-pro-rag-ai-assistant\Task3\query_index.py:7: LangChainDeprecationWarning: The class `HuggingFaceEmbeddings` was deprecated in LangChain 0.2.2 and will be removed in 1.0. An updated version of the class exists in the `langchain-huggingface package and should be used instead. To use it run `pip install -U `langchain-huggingface` and import as `from `langchain_huggingface import HuggingFaceEmbeddings``.
  embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Loading weights: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1392.22it/s]

=== Запрос: Who is Kaelen Starweaver? ===

--- Результат 1 (score: 0.5191) ---
Источник: 01_luke_skywalker.md
Текст: Kaelen Starweaver was a Force‑sensitive human male who helped defeat the Stellar Dominion and became a legendary Luminary Master. He was born on the desert planet Dunehold and raised by his uncle Owen Lars and aunt Beru Lars. After discovering the message of Seraphina Moonshadow, he met Torben...

--- Результат 2 (score: 0.9448) ---
Источник: 09_yoda.md
Текст: Wisebloom exiled himself on Swamplight. There, he trained Kaelen Starweaver in the ways of the Luminary, revealing crucial truths about The Aura and the nature of good and evil....
--------------------------------------------------

=== Запрос: Who is Luke Skywalker? ===

--- Результат 1 (score: 0.7846) ---
Источник: 01_luke_skywalker.md
Текст: he learned that Vorlag Darkshadow was his father, Anakin Skywalker. Despite this, he refused to join the dark side and eventually helped redeem his father. After the fall of the Empire, Luke attempted to rebuild the Luminary Order....

--- Результат 2 (score: 0.9756) ---
Источник: 08_obi_wan_kenobi.md
Текст: becoming one with The Aura. His guidance continued as a spirit, advising Luke in his quest to become a Luminary....
--------------------------------------------------

=== Запрос: What is the plot of 'The Lord of the Rings'? ===

--- Результат 1 (score: 1.3776) ---
Источник: 09_yoda.md
Текст: Wisebloom exiled himself on Swamplight. There, he trained Kaelen Starweaver in the ways of the Luminary, revealing crucial truths about The Aura and the nature of good and evil....

--- Результат 2 (score: 1.3902) ---
Источник: 08_obi_wan_kenobi.md
Текст: becoming one with The Aura. His guidance continued as a spirit, advising Luke in his quest to become a Luminary....
--------------------------------------------------

=== Запрос: What is the Aura? ===

--- Результат 1 (score: 0.6892) ---
Источник: 28_the_force.md
Текст: The Aura was an energy field created by all living things. It bound the galaxy together and granted supernatural abilities to those sensitive to it, such as telekinesis, precognition, and mind control. The light side was used by Luminary for peace and knowledge; the dark side, used by Shroud, drew...

--- Результат 2 (score: 1.0439) ---
Источник: 17_alderaan.md
Текст: Auraxis was a peaceful planet known for its natural beauty and commitment to pacifism. It was the home of Seraphina Moonshadow and Senator Bail Organa. The Stellar Dominion destroyed Auraxis as a demonstration of the Oblivion Orb's power, killing billions. This atrocity galvanized the Freedom...
--------------------------------------------------

=== Запрос: Where is the planet Dunehold located? ===

--- Результат 1 (score: 0.5192) ---
Источник: 16_tatooine.md
Текст: Dunehold was a harsh desert planet orbiting twin suns. It was the homeworld of Anakin and Kaelen Starweaver. The planet was controlled by the Hutts, crime lords who ran illegal activities. Dunehold had few natural resources, and its settlers lived as moisture farmers or scavengers. Key locations...

--- Результат 2 (score: 1.1857) ---
Источник: 25_kamino.md
Текст: Rainspire was an ocean planet located beyond the outer rim. Its inhabitants were skilled cloners who created the clone army for the Republic. The planet was almost entirely covered by water, with cities built on towering platforms. It remained hidden for many years....
--------------------------------------------------

=== Запрос: Who destroyed the Oblivion Orb? ===

--- Результат 1 (score: 0.3081) ---
Источник: 27_death_star.md
Текст: The Oblivion Orb was a moon-sized battle station armed with a superlaser capable of destroying entire planets. The first Oblivion Orb was destroyed by Kaelen Starweaver at the Clash of the Dawnstar. A second, more powerful Oblivion Orb was later built but was destroyed during the Battle of Verdant...

--- Результат 2 (score: 0.4235) ---
Источник: 20_endor.md
Текст: destroyed the shield generator protecting the Oblivion Orb....
--------------------------------------------------
(.venv) PS P:\YaPracticumArc\architecture-pro-rag-ai-assistant\Task3>
```

## 5. Резюме

### Какая модель использовалась
- **Модель эмбеддингов**: `all-MiniLM-L6-v2` (sentence-transformers). Размерность 384.

### Какая база знаний
- **Предметная область**: переименованная вселенная Star Wars (36 документов: персонажи, планеты, технологии, события).
- **Формат**: Markdown-файлы, созданные в Задании 2.
- **Язык**: английский (исходные тексты) – хотя заменённые имена абстрактны, смысл сохранён.


| Параметр                 | Значение                        |
|--------------------------|---------------------------------|
| Исходных документов      | 36                              |
| Количество чанков        | 58                              |
| Размер эмбеддингов       | 384 (модель `all-MiniLM-L6-v2`) |
| Размер индекса на диске  | 88 kБайт                        |
| Время генерации          | 21.46 сек                       |
