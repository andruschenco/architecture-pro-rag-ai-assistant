# Задание 7. Аналитика покрытия и качества базы знаний


##### ! Для проверки работы telegram бота а также для доступа к `https://swapi.py4e.com/api/` потребуется VPN.

## Запуск тестирования через Docker (вручную)

Если необходимо очистить 
> docker builder prune -f

> P:\YaPracticumArc\architecture-pro-rag-ai-assistant_Task7\Task7
> cd P:\YaPracticumArc\architecture-pro-rag-ai-assistant\Task7

- Запуск тестов
> docker compose run --rm evaluator python evaluate.py

Автоматически запуск производится в контейнере `container_name: rag-updater`

Список артефактов 
------------------------------
### 1: Набор «золотых вопросов» (golden_questions.txt)
- [golden_questions](golden_questions.txt)

_Прим. Содержит положительные тесты на известные сущности и отрицательные тесты (искусственные пробелы) для проверки «слепых зон»._

------------------------------
### 2: Лог выполнения автоматических тестов (logs/evaluation_report.jsonl)
Результаты реального прогона тестов, сохранённые в структурированном JSONL-формате с фиксацией меток времени, скоров схожести и статусов успешности.
- [evaluation_report.jsonl](logs/evaluation_report.jsonl)

------------------------------
### 3: Скрипт автоматического тестирования (evaluate.py)
Полный код модуля для контейнера evaluator, выполняющий чтение вопросов, семантический поиск, калибровку скоров и логирование результатов [тут](evaluate.py)
- Периодичность запуска тестов обеспечивается через "_sleep в контейнере_" `bash -c "while true; do python evaluate.py; sleep 3600; done"`. 
- Запуск тестов вручную доступен командой `docker compose run --rm evaluator python evaluate.py`
- Лог работы скрипта см. ниже заголовок -> Заголовок _"Лог автоматического тестирования"_

------------------------------
###  4: Аналитический отчёт (analysis_report.md)
Содержит выводы по качеству покрытия базы знаний и рекомендации по её улучшению.
- [analysis_report](analysis_report.md)

- Каждый запуск evaluate.py создает/обновляет файл analysis_report_auto.md в котором описывается результат анализа.  
------------------------------------------------------------------

### Немного о содержимом

```
├── faiss_index/                  # Сериализованная векторная база данных 
│   ├── index.faiss
│   └── index.pkl
├── knowledge_base/               # Уникальная база знаний 
│   ├── 01_luke_skywalker.md
│   ├── ... (36 файлов сгенерированные скриптом) ...
│   ├── 36_clash_of_the_dawnstar.md
│   ├── Calamari_Cruiser.md       # Новые файлы, полученные из SWAPI
│   ├── Dathomir.md
│   ├── Executor.md
│   ├── Lobot.md
│   ├── Naboo_Royal_Starship.md
│   ├── Pau'an.md
│   ├── Quermian.md
│   ├── Saleucami.md
│   ├── Sand_Crawler.md
│   ├── Trandosha.md
│   ├── Yoda.md
│   └── malicious.md              # «Вредоносный» файл для проверки уязвимостей (Задание 5)
├── logs/                         # Все системные и аналитические логи проекта
│   ├── bot.log                   # Логи работы интерфейса
│   ├── updater.log               # История работы демона обновлений (Задание 6)
│   ├── requests.jsonl            # Лог запросов пользователей к боту (Задание 7)
│   └── evaluation_report.jsonl   # Итоговые метрики автотестирования RAG (Задание 7)
├── .env                          # Файл с переменными окружения (TELEGRAM_BOT_TOKEN)
├── analysis_report.md            # Финальный аналитический отчёт с выводами (Задание 7)
├── docker-compose.yml            # Спецификация запуска многоконтейнерного стека
├── Dockerfile.bot                # Инструкция сборки контейнера Telegram-бота (Задание 4)
├── Dockerfile.dev                # Инструкция сборки контейнера валидации (Задание 7)
├── Dockerfile.updater            # Инструкция сборки контейнера обновлений (Задание 6)
├── evaluate.py                   # Скрипт автоматического тестирования качества (Задание 7)
├── golden_questions.txt          # Калиброванный «золотой набор» вопросов (Задание 7)
├── remove_entities.py            # Модуль динамического шифрования терминов (Задание 2 & 5)
├── requirements.txt              # Список зависимостей проекта (LangChain, FAISS, и др.)
├── requirements-updater.txt      # Список зависимостей проекта для контейнера updater (Задание 6)  
├── sequence_diagram.puml         # Архитектурная диаграмма последовательности PlantUML (Задание 6 & 7)
├── telegram_bot.py               # Код RAG-бота с техниками Few-Shot и CoT (Задание 4)
├── terms_map.json                # Действующий словарь соответствия терминов (Задание 2)
└── updater.py                    # Автоматический демон обновления индекса (Задание 6)


```

------------------------------------------------------------------
### Лог автоматического тестирования
```
2026-06-18 00:52:23.269 | /app/evaluate.py:8: DeprecationWarning: `langchain-community` is being sunset and is no longer actively maintained. See https://github.com/langchain-ai/langchain-community/issues/674 for details and migration guidance toward standalone integration packages.
2026-06-18 00:52:23.269 |   from langchain_community.vectorstores import FAISS
2026-06-18 00:52:37.622 | Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
2026-06-18 00:52:37.754 | 
2026-06-18 00:52:37.754 | modules.json:   0% 0.00/349 [00:00<?, ?B/s]
2026-06-18 00:52:37.754 | modules.json: 100% 349/349 [00:00<00:00, 431kB/s]
2026-06-18 00:52:38.042 | 
2026-06-18 00:52:38.042 | config_sentence_transformers.json:   0% 0.00/116 [00:00<?, ?B/s]
2026-06-18 00:52:38.042 | config_sentence_transformers.json: 100% 116/116 [00:00<00:00, 177kB/s]
2026-06-18 00:52:38.540 | 
2026-06-18 00:52:38.540 | README.md:   0% 0.00/10.5k [00:00<?, ?B/s]
2026-06-18 00:52:38.540 | README.md: 100% 10.5k/10.5k [00:00<00:00, 3.79MB/s]
2026-06-18 00:52:39.043 | 
2026-06-18 00:52:39.043 | sentence_bert_config.json:   0% 0.00/53.0 [00:00<?, ?B/s]
2026-06-18 00:52:39.043 | sentence_bert_config.json: 100% 53.0/53.0 [00:00<00:00, 54.3kB/s]
2026-06-18 00:52:39.493 | 
2026-06-18 00:52:39.493 | config.json:   0% 0.00/612 [00:00<?, ?B/s]
2026-06-18 00:52:39.493 | config.json: 100% 612/612 [00:00<00:00, 557kB/s]
2026-06-18 00:53:01.963 | 
2026-06-18 00:53:01.963 | model.safetensors:   0% 0.00/90.9M [00:00<?, ?B/s]
2026-06-18 00:53:01.963 | model.safetensors:   0% 0.00/90.9M [00:00<?, ?B/s]
2026-06-18 00:53:01.963 | model.safetensors: 100% 90.9M/90.9M [00:21<00:00, 4.18MB/s]
2026-06-18 00:53:01.963 | model.safetensors: 100% 90.9M/90.9M [00:21<00:00, 4.15MB/s]
2026-06-18 00:53:02.669 | 
2026-06-18 00:53:02.669 | Loading weights:   0% 0/103 [00:00<?, ?it/s]
2026-06-18 00:53:02.669 | Loading weights:  33% 34/103 [00:00<00:00, 319.30it/s]
2026-06-18 00:53:02.669 | Loading weights:  64% 66/103 [00:00<00:00, 315.80it/s]
2026-06-18 00:53:02.669 | Loading weights: 100% 103/103 [00:00<00:00, 363.44it/s]
2026-06-18 00:53:03.750 | 
2026-06-18 00:53:03.750 | tokenizer_config.json:   0% 0.00/350 [00:00<?, ?B/s]
2026-06-18 00:53:03.750 | tokenizer_config.json: 100% 350/350 [00:00<00:00, 225kB/s]
2026-06-18 00:53:05.112 | 
2026-06-18 00:53:05.112 | vocab.txt:   0% 0.00/232k [00:00<?, ?B/s]
2026-06-18 00:53:05.112 | vocab.txt: 100% 232k/232k [00:00<00:00, 3.78MB/s]
2026-06-18 00:53:05.450 | 
2026-06-18 00:53:05.450 | tokenizer.json:   0% 0.00/466k [00:00<?, ?B/s]
2026-06-18 00:53:05.450 | tokenizer.json: 100% 466k/466k [00:00<00:00, 8.50MB/s]
2026-06-18 00:53:05.929 | 
2026-06-18 00:53:05.929 | special_tokens_map.json:   0% 0.00/112 [00:00<?, ?B/s]
2026-06-18 00:53:05.929 | special_tokens_map.json: 100% 112/112 [00:00<00:00, 112kB/s]
2026-06-18 00:53:06.635 | 
2026-06-18 00:53:06.635 | config.json:   0% 0.00/190 [00:00<?, ?B/s]
2026-06-18 00:53:06.635 | config.json: 100% 190/190 [00:00<00:00, 220kB/s]
2026-06-18 00:53:06.853 | === ПУТИ К ФАЙЛАМ ===
2026-06-18 00:53:06.853 | BASE_DIR:               /app
2026-06-18 00:53:06.853 | FAISS_INDEX_DIR:        /app/faiss_index
2026-06-18 00:53:06.853 | LOGS_DIR:               /app/logs
2026-06-18 00:53:06.853 | GOLDEN_QUESTIONS_FILE:  /app/golden_questions.txt
2026-06-18 00:53:06.853 | EVAL_LOG_FILE:          /app/logs/evaluation_report.jsonl
2026-06-18 00:53:06.853 | 
2026-06-18 00:53:06.853 | === ПРОВЕРКА СУЩЕСТВОВАНИЯ ===
2026-06-18 00:53:06.855 | BASE_DIR существует:               True
2026-06-18 00:53:06.862 | FAISS_INDEX_DIR существует:        True
2026-06-18 00:53:06.871 | LOGS_DIR существует:               True
2026-06-18 00:53:06.877 | GOLDEN_QUESTIONS_FILE существует:  True
2026-06-18 00:53:06.877 | 
2026-06-18 00:53:06.899 | Файл golden_questions.txt успешно обновлен актуальными терминами из базы!
2026-06-18 00:53:06.899 | 
2026-06-18 00:53:06.899 | === ЗАПУСК АВТОМАТИЧЕСКОГО ТЕСТИРОВАНИЯ RAG ===
2026-06-18 00:53:07.172 | Запрос: 'What are the technical specifications of Kaelen Starweaver?'
2026-06-18 00:53:07.172 | -> Статус: YES | Источников: 3 | Score: 1.2777
2026-06-18 00:53:07.172 | 
2026-06-18 00:53:07.232 | Запрос: 'Tell me about the vehicle named Vorlag Darkshadow?'
2026-06-18 00:53:07.232 | -> Статус: YES | Источников: 3 | Score: 1.1051
2026-06-18 00:53:07.232 | 
2026-06-18 00:53:07.296 | Запрос: 'What is the cost or classification of Seraphina Moonshadow?'
2026-06-18 00:53:07.296 | -> Статус: YES | Источников: 3 | Score: 1.1837
2026-06-18 00:53:07.296 | 
2026-06-18 00:53:07.358 | Запрос: 'What is the climate or terrain of planet Jaxx Renn?'
2026-06-18 00:53:07.358 | -> Статус: YES | Источников: 3 | Score: 0.9888
2026-06-18 00:53:07.358 | 
2026-06-18 00:53:07.436 | Запрос: 'Where is the main location of the artifact Voiddrildelta_SYSTEM_UNKNOWN?'
2026-06-18 00:53:07.436 | -> Статус: CORRECT_REJECTION | Источников: 0 | Score: 1.2792
2026-06-18 00:53:07.436 | 
2026-06-18 00:53:07.498 | Запрос: 'Who created the classified weapon Voltplazetron_SECRET_QA?'
2026-06-18 00:53:07.498 | -> Статус: CORRECT_REJECTION | Источников: 0 | Score: 1.3115
2026-06-18 00:53:07.498 | 
2026-06-18 00:53:07.511 | Тестирование завершено. Результаты сохранены в /app/logs/evaluation_report.jsonl
2026-06-18 00:53:07.529 | Аналитический Markdown-отчет успешно сохранен в /app/logs/analysis_report_auto.md
```