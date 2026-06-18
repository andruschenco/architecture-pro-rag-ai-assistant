import os
import glob
import time
import warnings
from typing import List

# Отключаем назойливые предупреждения об устаревании
warnings.filterwarnings("ignore", category=DeprecationWarning)

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

# Возвращаем импорты из community (теперь без предупреждений в консоли)
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS


def load_documents_from_folder(folder_path: str) -> List[Document]:
    """Загружает все .md файлы из папки как документы LangChain."""
    documents = []
    if not os.path.exists(folder_path):
        print(f"Предупреждение: Папка '{folder_path}' не найдена.")
        return documents

    for file_path in glob.glob(os.path.join(folder_path, "*.md")):
        try:
            # Используем встроенный TextLoader
            loader = TextLoader(file_path, encoding="utf-8")
            docs = loader.load()
            for doc in docs:
                doc.metadata["source"] = os.path.basename(file_path)
            documents.extend(docs)
        except Exception as e:
            print(f"Ошибка при загрузке файла {file_path}: {e}")
    return documents

def split_documents(docs: List[Document], chunk_size: int = 300, chunk_overlap: int = 50) -> List[Document]:
    """Разбивает документы на чанки заданного размера."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    return text_splitter.split_documents(docs)

def build_vector_index(docs: List[Document], model_name: str = "all-MiniLM-L6-v2") -> FAISS:
    """Создаёт FAISS индекс на основе эмбеддингов."""
    embeddings = HuggingFaceEmbeddings(model_name=model_name)
    vectorstore = FAISS.from_documents(docs, embeddings)
    return vectorstore

def main():
    start_time = time.time()

    # 1. Загрузка
    print("Загрузка документов...")
    documents = load_documents_from_folder("knowledge_base")
    print(f"Загружено файлов: {len(documents)}")
    if not documents:
        print("Нет документов для индексации. Выход.")
        return

    # 2. Разделение на чанки
    print("Разделение текста на чанки...")
    chunks = split_documents(documents)
    print(f"Создано чанков: {len(chunks)}")

    # 3. Индексация
    print("Создание векторного индекса...")
    vector_store = build_vector_index(chunks)

    # 4. Сохранение индекса локально
    vector_store.save_local("faiss_index")
    
    end_time = time.time()
    print(f"Индексация успешно завершена за {end_time - start_time:.2f} сек.")

if __name__ == "__main__":
    main()
