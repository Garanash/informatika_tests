from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
import requests
from bs4 import BeautifulSoup
import re
import os
from urllib.parse import urljoin, urlparse
from pathlib import Path

from app.db.database import get_db
from app.db.models import Task
from app.core.config import settings

router = APIRouter()


class ParseRequest(BaseModel):
    exam_type: str  # ОГЭ или ЕГЭ
    topic: str
    task_number: Optional[int] = None


def download_image(image_url: str, base_url: str) -> Optional[str]:
    try:
        if not image_url.startswith('http'):
            image_url = urljoin(base_url, image_url)
        
        response = requests.get(image_url, timeout=10)
        if response.status_code == 200:
            parsed_url = urlparse(image_url)
            filename = os.path.basename(parsed_url.path)
            if not filename:
                filename = f"image_{hash(image_url)}.jpg"
            
            upload_dir = Path(settings.UPLOAD_DIR)
            upload_dir.mkdir(exist_ok=True)
            
            file_path = upload_dir / filename
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            return f"/uploads/{filename}"
    except Exception as e:
        print(f"Error downloading image {image_url}: {e}")
    return None


def parse_tasks_from_page(html_content: str, base_url: str, exam_type: str, topic: str, task_number: Optional[int] = None) -> List[dict]:
    soup = BeautifulSoup(html_content, 'html.parser')
    tasks = []
    
    # Удаляем скрипты и стили
    for script in soup(["script", "style"]):
        script.decompose()
    
    # Пытаемся найти задачи разными способами
    task_blocks = []
    
    # Способ 1: поиск по классам
    task_blocks.extend(soup.find_all(['div', 'p'], class_=re.compile(r'task|problem|question|ege', re.I)))
    
    # Способ 2: поиск по id
    if not task_blocks:
        task_blocks.extend(soup.find_all('div', id=re.compile(r'task|problem|ege', re.I)))
    
    # Способ 3: поиск по структуре (если есть нумерация)
    if not task_blocks:
        # Ищем элементы, содержащие текст "Задание" или "Задача"
        for elem in soup.find_all(['div', 'p', 'td']):
            text = elem.get_text()
            if re.search(r'задани[ея]|задача', text, re.I) and len(text) > 50:
                task_blocks.append(elem)
    
    # Если ничего не найдено, берем весь контент страницы
    if not task_blocks:
        main_content = soup.find('body') or soup
        task_blocks = [main_content]
    
    for block in task_blocks:
        try:
            # Сохраняем HTML для лучшего отображения
            content_html = str(block)
            content = block.get_text(separator='\n', strip=True)
            
            if not content or len(content) < 20:
                continue
            
            # Ищем изображения
            images = block.find_all('img')
            image_url = None
            if images:
                for img in images:
                    img_src = img.get('src')
                    if img_src:
                        image_url = download_image(img_src, base_url)
                        if image_url:
                            break
            
            # Ищем ответ (разные варианты)
            correct_answer = ""
            answer_patterns = [
                r'Ответ[:\s]+([^\n]+)',
                r'ответ[:\s]+([^\n]+)',
                r'Ответ:\s*([^\n]+)',
                r'ОТВЕТ[:\s]+([^\n]+)',
            ]
            
            for pattern in answer_patterns:
                answer_match = re.search(pattern, content, re.I)
                if answer_match:
                    correct_answer = answer_match.group(1).strip()
                    # Очищаем от лишних символов
                    correct_answer = re.sub(r'[^\w\s\-.,;:()\[\]]', '', correct_answer)
                    if correct_answer:
                        break
            
            # Если ответ не найден, пытаемся найти в конце текста
            if not correct_answer:
                lines = content.split('\n')
                for line in reversed(lines[-5:]):
                    if re.search(r'ответ|answer', line, re.I):
                        answer_match = re.search(r'[:\s]+(.+)', line, re.I)
                        if answer_match:
                            correct_answer = answer_match.group(1).strip()
                            break
            
            # Используем HTML контент для лучшего отображения
            task_content = content_html if len(content_html) < 10000 else content
            
            task_num = task_number if task_number else 1
            
            task_data = {
                'topic': topic,
                'task_number': task_num,
                'exam_type': exam_type,
                'content': task_content,
                'image_url': image_url,
                'correct_answer': correct_answer or "Не указан"
            }
            
            tasks.append(task_data)
        except Exception as e:
            print(f"Error parsing task block: {e}")
            continue
    
    return tasks


@router.post("/parse")
def parse_tasks(
    parse_request: ParseRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    base_url = "https://kpolyakov.spb.ru/school/ege/generate.htm"
    
    try:
        # Формируем параметры запроса в зависимости от типа экзамена
        if parse_request.exam_type.lower() == 'егэ':
            params = {
                'variant': 'all',
                'topic': parse_request.topic,
            }
        else:  # ОГЭ
            params = {
                'variant': 'all',
                'topic': parse_request.topic,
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
            parse_request.exam_type,
            parse_request.topic,
            parse_request.task_number
        )
        
        created_count = 0
        for task_data in tasks_data:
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
        
        return {
            "message": f"Parsed {len(tasks_data)} tasks, created {created_count} new tasks"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing tasks: {str(e)}")


@router.get("/topics")
def get_available_topics(exam_type: str):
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
                if value and text:
                    topics.append({'value': value, 'text': text})
        
        return {"topics": topics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching topics: {str(e)}")

