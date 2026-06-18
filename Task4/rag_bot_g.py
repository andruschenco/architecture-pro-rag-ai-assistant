import os
import sys
import warnings
warnings.filterwarnings("ignore")

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from transformers import AutoModelForCausalLM, AutoTokenizer, TextStreamer


# ========== 1. ЗАГРУЗКА ИНДЕКСА ==========
def load_vectorstore():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    index_path = "faiss_index"
    if not os.path.exists(index_path):
        alternative_path = os.path.join("..", "Task3", "faiss_index")
        if os.path.exists(alternative_path):
            index_path = alternative_path
    return FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)


# ========== 2. НАСТРОЙКА ЛОКАЛЬНОЙ МОДЕЛИ ==========
MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"
print("Загрузка токенизатора и легкой модели (Qwen 0.5B)...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)


# ========== 3. FEW-SHOT ПРИМЕРЫ (НА АНГЛИЙСКОМ ДЛЯ СИНХРОНИЗАЦИИ С МОДЕЛЬЮ) ==========
FEW_SHOT_EXAMPLES = """
Q: Who is Luke Skywalker?
A:
Step 1: I need to find information about Luke Skywalker in the context.
Step 2: The text states that Luke Skywalker is a powerful Luminary Knight who defeated the Stellar Dominion.
Step 3: I will formulate the final answer based on these facts.
Final Answer: Luke Skywalker is a powerful Luminary Knight known for his role in the defeat of the Stellar Dominion.

Q: What is the HyperRelay?
A:
Step 1: I need to find the definition of HyperRelay in the provided text.
Step 2: According to the context, HyperRelay is a faster-than-light transportation network powered by VoidCore.
Step 3: I will extract this exact formulation for the response.
Final Answer: The HyperRelay is a faster-than-light transportation network powered by VoidCore technology.
"""


# ========== 4. ЖЕСТКИЙ ПРОМПТ С COT И ОГРАНИЧЕНИЕМ ЗНАНИЙ ==========
STRICT_COT_TEMPLATE = """You are a helpful assistant that answers questions based only on the provided context.
First, think step by step (write down your Steps), then give the final Answer.

Тебе категорически ЗАПРЕЩЕНО использовать любые свои внешние знания, выходить за рамки контекста или домысливать информацию.
Если в предоставленном контексте нет прямого ответа на поставленный вопрос, или контекст пустой, ты обязан ответить строго фразой:
"Извините, в базе знаний нет информации для ответа на этот вопрос."

Вот примеры того, как нужно формировать ответ:
{FewShot}

Теперь ответь на следующий вопрос, используя контекст ниже.

Context:
{context}

Question: {input}
"""

prompt = PromptTemplate(
    template=STRICT_COT_TEMPLATE,
    input_variables=["context", "input"],
    partial_variables={"FewShot": FEW_SHOT_EXAMPLES}
)


# ========== 5. ИНТЕРФЕЙС С ПОТОКОВЫМ ВЫВОДОМ ==========
def main():
    print("Загрузка векторного индекса...")
    try:
        vectorstore = load_vectorstore()
    except Exception as e:
        print(f"Ошибка загрузки индекса FAISS: {e}")
        return

    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

    print("\n=== RAG Bot на Qwen 0.5B CPU (для выхода введите 'exit') ===")
    while True:
        try:
            query = input("\nYou: ")
            if query.lower() in ["exit", "quit"]:
                break
            if not query.strip():
                continue

            # Слегка очищаем запрос от случайных префиксов Q: или Q:, если пользователь их ввел
            clean_query = query.replace("Q:", "").replace("q:", "").strip()

            # === ПРОГРАММНЫЙ ФИЛЬТР (УСТРОЖЕННЫЙ) ===
            docs_with_scores = vectorstore.similarity_search_with_score(clean_query, k=3)

            keywords = [word.lower() for word in clean_query.split() if len(word) > 4]
            context_text = "\n\n".join([doc.page_content.lower() for doc, score in docs_with_scores])

            # Проверяем наличие ключевых слов
            has_keyword = any(keyword in context_text for keyword in keywords)

            # ИСПРАВЛЕНО: Добавляем жесткое отсечение по расстоянию эмбеддингов (score > 1.05)
            # Если документы слишком далеки по смыслу — это чужой вопрос
            if not docs_with_scores or docs_with_scores[0][1] > 1.05 or (keywords and not has_keyword):
                print("Bot: Извините, в базе знаний нет информации для ответа на этот вопрос.")
                print("\n[Sources:]\n  - Отклонено фильтром верификации контекста")
                continue
            # ===============================================================

            clean_docs = [doc for doc, score in docs_with_scores]
            pure_context = "\n\n".join([doc.page_content for doc in clean_docs])

            full_prompt = prompt.format(context=pure_context, input=clean_query)
            inputs = tokenizer(full_prompt, return_tensors="pt")
            streamer = TextStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)

            print("Bot:\n")
            sys.stdout.flush()

            model.generate(
                **inputs,
                max_new_tokens=250,
                temperature=0.1, # Низкая температура делает модель менее склонной к замене имен
                do_sample=True,
                streamer=streamer
            )
            print()

            print("\n[Sources:]")
            for doc in clean_docs:
                print(f"  - {doc.metadata.get('source', 'unknown')}")

        except Exception as e:
            print(f"\nПроизошла ошибка при обработке запроса: {e}")

if __name__ == "__main__":
    main()
