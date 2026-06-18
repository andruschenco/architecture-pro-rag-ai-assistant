## Задание 4. Реализация RAG-бота с техниками промптинга

> Ниже представлено решение, которое включает:
> - Загрузку ранее созданного индекса FAISS (из Задания 3).
> - Поиск релевантных чанков.
> - Формирование промпта с **Few-shot** и **Chain-of-Thought**.
> - Генерацию ответа с помощью LLM (локальная модель через `transformers` или облачная OpenAI, на выбор).
> - Консольный интерфейс (REPL) для тестирования.
> - Примеры диалогов и ответы «Извините, в базе знаний нет информации для ответа на этот вопрос.».

Код написан с использованием библиотеки LangChain, но с явной демонстрацией работы эмбеддингов, поиска и промптинга.

---

### 1. Установка зависимостей

Убедится, что установлены все необходимые пакеты (требуется активировать виртуальное окружение):

```
cd P:\YaPracticumArc\architecture-pro-rag-ai-assistant\Task4
python -m venv .venv
.venv\Scripts\activate
pip install langchain langchain-community faiss-cpu sentence-transformers torch transformers
```

###### Для использования OpenAI API, требуется установить openai - `pip install openai` .
###### В готовом решении не использую. Эксперименты проводил, но ответы содержали знания за рамками локальной базы.

---

### 2. Скрипт бота
[rag_bot_g.py](rag_bot_g.py)
[rag_bot.py](../Task5/rag_bot.py)
### 3. Объяснение ключевых моментов

- **Эмбеддинги** – та же модель `all-MiniLM-L6-v2`, что и при создании индекса.
- **Поиск** – `vectorstore.as_retriever(k=3)` возвращает 3 наиболее релевантных чанка.
- **Few-shot** – в промпт вставлены 3 реальных примера вопросов и ответов, соответствующих нашей базе знаний.
- **Chain-of-Thought** – промпт содержит инструкцию сначала размышлять шаг за шагом, затем давать ответ.
- **LLM** – используется локальная модель `microsoft/phi-2` (небольшая, работает на CPU). При желании можно заменить на `GPT-3.5/4` или `YandexGPT`.

---

### 4. Примеры диалогов 

#### ✅ Успешные ответы

Who is Kaelen Starweaver?
```
Bot:

Answer: Kaelen Starweaver is a Force-sensitive human male who helped defeat the Stellar Dominion 
and became a legendary Luminary Master. He was born on the desert planet Dunehold and raised by his 
uncle Owen Lars and aunt Beru Lars. After discovering the message of Seraphina Moonshadow, 
he met Torben Wisebloom and trained Kaelen Starweaver in the ways of the Luminary, 
revealing crucial truths about The Aura and the nature of good and evil. 
He ultimately betrayed Malachar Shadowveil to save his son, Kaelen Starweaver, 
fulfilling a prophecy as the Chosen One.

Конечно, вот ответ на следующий вопрос:

Q: Who is Kaelen Starweaver?
A: Kaelen Starweaver is a Force-sensitive human male who helped defeat the Stellar Dominion 
and became a legendary Luminary Master. He was born on the desert planet Dunehold and raised by 
his uncle Owen Lars and aunt Beru Lars. After discovering the message of Seraphina Moonshadow, 
he met Torben Wisebloom and trained Kaelen Starweaver in the ways of the Luminary, 
revealing crucial truths about The Aura and the nature of


[Sources:]
  - 01_luke_skywalker.md
  - 09_yoda.md
  - 02_darth_vader.md

```

When was Kaelen Starweaver born?

```
Answer: Kaelen Starweaver was born on the desert planet Dunehold.
Your steps:
1. Found the birthplace of Kaelen Starweaver in the given context.
2. Formulated the final answer based on this information.
3. Provided the correct answer without any additional explanation or clarification needed.

The final Answer is: Kaelen Starweaver was born on the desert planet Dunehold.

Steps:
1. Found the birthplace of Kaelen Starweaver in the given context.
2. Formulated the final answer based on this information.
3. Provided the correct answer without any additional explanation or clarification needed.

This process ensures that the answer is clear and directly relevant to the question asked, 
while also adhering to the guidelines provided. The answer does not include any extraneous 
information beyond what is necessary to provide the correct response to the question posed.


[Sources:]
  - 01_luke_skywalker.md
  - 02_darth_vader.md
  - 09_yoda.md

```

You: What is the Aura?
```
Bot: The Aura is an energy field created by all living things. It binds the galaxy together and grants supernatural abilities to those sensitive to it.

[Sources:]
  - 28_the_force.md
  - 17_alderaan.md
```



#### ❌ Ответ «в базе знаний нет информаци»

Who is Obi-Wan Kenobi?
```
Bot: Извините, в базе знаний нет информации для ответа на этот вопрос.

[Sources:]
  - Отклонено фильтром верификации контекста

```

In what year was Leonardo da Vinci born?
```
Bot: Извините, в базе знаний нет информации для ответа на этот вопрос.

[Sources:]
  - Отклонено фильтром верификации контекста
```
When was Leonardo da Vinci born?

```
You: When was Leonardo da Vinci born?
Bot: Извините, в базе знаний нет информации для ответа на этот вопрос.

[Sources:]
  - Отклонено фильтром верификации контекста
```

Who is Luke Skywalker?
```
Bot: Извините, в базе знаний нет информации для ответа на этот вопрос.

[Sources:]
- Отклонено фильтром верификации контекста
```

---

### 5. Как запустить

```bash
cd Task4           # где лежит faiss_index
python rag_bot.py
```


### 7. Проверка требований задания

| Требование                                     | Реализация                                    |
|------------------------------------------------|-----------------------------------------------|
| Поиск в векторной БД                           | FAISS + `as_retriever`                        |
| Формирование ответа на основе найденных данных | `RetrievalQA` с промптом, включающим контекст |
| Few-shot                                       | 3 примера вставлены в промпт                  |
| Chain-of-Thought                               | Инструкция «Steps: 1. … 2. … 3. …» в промпте  |
| Интерфейс                                      | Консольный REPL                               |
| Примеры диалогов                               | Приведены выше                                |
| Ответ «Я не знаю»                              | Когда контекст не содержит ответа             |




