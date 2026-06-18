#!/usr/bin/env python3
import json
import re
import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TERMS_MAP_FILE = BASE_DIR / "terms_map.json"

# Фабрика вымышленных названий (Задание 2)
# Из этих слогов скрипт будет собирать научно-фантастические имена на лету
PREFIXES = ["Xarn", "Void", "Synth", "Zeta", "Krypt", "Astro", "Chron", "Volt", "Neo", "Vortex"]
MIDDLES = ["vel", "core", "flux", "tech", "quad", "strix", "dril", "mech", "phaze", "plex"]
SUFFIXES = ["gor", "us", "on", "X", "prime", "alpha", "delta", "tron", "ite", "ы"]

def generate_random_name():
    """Генерирует уникальное вымышленное имя."""
    pre = random.choice(PREFIXES)
    mid = random.choice(MIDDLES)
    suf = random.choice(SUFFIXES)
    return f"{pre}{mid}{suf}"

def load_terms_map():
    """Загружает существующий словарь замен."""
    if TERMS_MAP_FILE.exists():
        try:
            with open(TERMS_MAP_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_terms_map(terms_map):
    """Сохраняет словарь замен на диск."""
    with open(TERMS_MAP_FILE, "w", encoding="utf-8") as f:
        json.dump(terms_map, f, ensure_ascii=False, indent=4)

def mask_text(text: str, entity_name: str) -> str:
    """
    Динамически находит реальное имя в тексте, придумывает ему 
    вымышленную замену, сохраняет в словарь и маскирует текст.
    """
    if not text or not entity_name:
        return text
        
    terms_map = load_terms_map()
    
    # Если для этой сущности еще нет вымышленного имени — генерируем
    if entity_name not in terms_map:
        # Защита от дубликатов вымышленных имен
        new_name = generate_random_name()
        while new_name in terms_map.values():
            new_name = generate_random_name()
            
        terms_map[entity_name] = new_name
        save_terms_map(terms_map)
        
    # Сначала заменяем базовое имя сущности
    masked_name = terms_map[entity_name]
    
    # Используем регулярное выражение для замены с игнорированием регистра
    pattern = re.compile(re.escape(entity_name), re.IGNORECASE)
    text = pattern.sub(masked_name, text)
    
    # Автоматический поиск и замена других СУЩЕСТВУЮЩИХ терминов, 
    # которые уже были когда-то сохранены в terms_map.json
    for real_term, fake_term in terms_map.items():
        if real_term != entity_name:
            term_pattern = re.compile(re.escape(real_term), re.IGNORECASE)
            text = term_pattern.sub(fake_term, text)
            
    return text
