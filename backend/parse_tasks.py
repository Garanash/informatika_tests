#!/usr/bin/env python3
"""
Скрипт для одноразового парсинга всех задач с сайта kpolyakov.spb.ru
Запускать один раз для заполнения базы данных
"""

import sys
import os
from pathlib import Path

# Добавляем корневую директорию в путь
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine
from app.db.models import Base, Task
from app.api.v1.parser import parse_tasks_from_page, download_image
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
from typing import List, Optional


def get_all_topics(exam_type: str) -> List[dict]:
    """Получить список всех доступных тем"""
    base_url = "https://kpolyakov.spb.ru/school/ege/generate.htm"
    
    try:
        response = requests.get(base_url, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        topics = []
        
        select_elements = soup.find_all('select', {'name': 'topic'})
        for select in select_elements:
            options = select.find_all('option')
            for option in options:
                value = option.get('value')
                text = option.get_text(strip=True)
                if value and text and value != '':
                    topics.append({'value': value, 'text': text})
        
        return topics
    except Exception as e:
        print(f"Ошибка получения тем: {e}")
        return []


def parse_all_tasks(exam_type: str = 'ЕГЭ', db: Session = None):
    """Парсинг всех задач для указанного типа экзамена"""
    if db is None:
        db = SessionLocal()
    
    base_url = "https://kpolyakov.spb.ru/school/ege/generate.htm"
    
    print(f"\n{'='*60}")
    print(f"Парсинг задач для {exam_type}")
    print(f"{'='*60}\n")
    
    # Получаем все темы
    topics = get_all_topics(exam_type)
    print(f"Найдено тем: {len(topics)}\n")
    
    total_parsed = 0
    total_created = 0
    
    for idx, topic in enumerate(topics, 1):
        topic_value = topic['value']
        topic_text = topic['text']
        
        print(f"[{idx}/{len(topics)}] Парсинг темы: {topic_text}")
        
        try:
            # Формируем параметры запроса
            if exam_type.lower() == 'егэ':
                params = {
                    'variant': 'all',
                    'topic': topic_value,
                }
            else:  # ОГЭ
                params = {
                    'variant': 'all',
                    'topic': topic_value,
                    'exam': 'oge'
                }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(base_url, params=params, headers=headers, timeout=30)
            response.raise_for_status()
            
            tasks_data = parse_tasks_from_page(
                response.text,
                base_url,
                exam_type,
                topic_text
            )
            
            created_count = 0
            for task_data in tasks_data:
                # Проверяем, существует ли уже такая задача
                existing = db.query(Task).filter(
                    Task.topic == task_data['topic'],
                    Task.task_number == task_data['task_number'],
                    Task.exam_type == task_data['exam_type']
                ).first()
                
                if not existing:
                    task = Task(**task_data)
                    db.add(task)
                    created_count += 1
            
            db.commit()
            
            total_parsed += len(tasks_data)
            total_created += created_count
            
            print(f"  → Найдено задач: {len(tasks_data)}, создано новых: {created_count}")
            
        except Exception as e:
            print(f"  ✗ Ошибка при парсинге темы '{topic_text}': {e}")
            db.rollback()
            continue
    
    print(f"\n{'='*60}")
    print(f"Итого для {exam_type}:")
    print(f"  Всего спарсено задач: {total_parsed}")
    print(f"  Создано новых: {total_created}")
    print(f"{'='*60}\n")
    
    return total_parsed, total_created


def main():
    """Главная функция"""
    print("\n" + "="*60)
    print("ПАРСИНГ ЗАДАЧ С САЙТА kpolyakov.spb.ru")
    print("="*60)
    
    # Создаем таблицы, если их нет
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Парсим задачи для ЕГЭ
        parse_all_tasks('ЕГЭ', db)
        
        # Парсим задачи для ОГЭ
        parse_all_tasks('ОГЭ', db)
        
        print("\n✅ Парсинг завершен успешно!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Парсинг прерван пользователем")
        db.rollback()
    except Exception as e:
        print(f"\n\n✗ Критическая ошибка: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

