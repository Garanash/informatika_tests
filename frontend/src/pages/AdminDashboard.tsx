import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient, Task, TestVariant, TestAttempt } from '../api/client'
import './AdminDashboard.css'

export default function AdminDashboard() {
  const [activeTab, setActiveTab] = useState<'tasks' | 'variants' | 'results'>('tasks')
  const [selectedVariant, setSelectedVariant] = useState<number | null>(null)

  return (
    <div className="admin-dashboard">
      <div className="container">
        <h1>Админ-панель</h1>
        <div className="tabs">
          <button
            className={activeTab === 'tasks' ? 'active' : ''}
            onClick={() => setActiveTab('tasks')}
          >
            Задачи
          </button>
          <button
            className={activeTab === 'variants' ? 'active' : ''}
            onClick={() => setActiveTab('variants')}
          >
            Варианты
          </button>
          <button
            className={activeTab === 'results' ? 'active' : ''}
            onClick={() => setActiveTab('results')}
          >
            Результаты
          </button>
        </div>

        {activeTab === 'tasks' && <TasksTab />}
        {activeTab === 'variants' && <VariantsTab />}
        {activeTab === 'results' && (
          <ResultsTab
            selectedVariant={selectedVariant}
            onVariantSelect={setSelectedVariant}
          />
        )}
      </div>
    </div>
  )
}

function TasksTab() {
  const [showAddForm, setShowAddForm] = useState(false)
  const [examType, setExamType] = useState('ЕГЭ')
  const [topic, setTopic] = useState('')

  const { data: tasks, isLoading } = useQuery({
    queryKey: ['tasks', examType, topic],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (examType) params.append('exam_type', examType)
      if (topic) params.append('topic', topic)
      const response = await apiClient.get(`/tasks?${params}`)
      return response.data
    },
  })

  const { data: topics } = useQuery({
    queryKey: ['topics', examType],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (examType) params.append('exam_type', examType)
      const response = await apiClient.get(`/tasks/topics/list?${params}`)
      return response.data
    },
  })

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => {
      await apiClient.delete(`/tasks/${id}`)
    },
    onSuccess: () => {
      window.location.reload()
    },
  })

  return (
    <div className="tasks-tab">
      <div className="section-header">
        <h2>Управление задачами</h2>
        <button onClick={() => setShowAddForm(!showAddForm)}>
          {showAddForm ? 'Отмена' : 'Добавить задачу'}
        </button>
      </div>

      {showAddForm && <AddTaskForm onClose={() => setShowAddForm(false)} />}

      <div className="filters">
        <select value={examType} onChange={(e) => setExamType(e.target.value)}>
          <option value="ЕГЭ">ЕГЭ</option>
          <option value="ОГЭ">ОГЭ</option>
        </select>
        <select value={topic} onChange={(e) => setTopic(e.target.value)}>
          <option value="">Все темы</option>
          {topics?.map((t: string) => (
            <option key={t} value={t}>{t}</option>
          ))}
        </select>
      </div>

      {isLoading ? (
        <div>Загрузка...</div>
      ) : (
        <div className="tasks-list">
          {tasks?.map((task: Task) => (
            <div key={task.id} className="task-card">
              <div className="task-header">
                <span className="task-number">Задача {task.task_number}</span>
                <span className="task-topic">{task.topic}</span>
                <button
                  className="delete-btn"
                  onClick={() => deleteMutation.mutate(task.id)}
                >
                  Удалить
                </button>
              </div>
              <div className="task-content" dangerouslySetInnerHTML={{ __html: task.content }} />
              {task.image_url && (
                <img src={`http://localhost:8000${task.image_url}`} alt="Task" />
              )}
              <div className="task-answer">Ответ: {task.correct_answer}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function AddTaskForm({ onClose }: { onClose: () => void }) {
  const [formData, setFormData] = useState({
    topic: '',
    task_number: 1,
    exam_type: 'ЕГЭ',
    content: '',
    image_url: '',
    correct_answer: '',
  })

  const createMutation = useMutation({
    mutationFn: async (data: typeof formData) => {
      await apiClient.post('/tasks', data)
    },
    onSuccess: () => {
      onClose()
      window.location.reload()
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate(formData)
  }

  return (
    <form className="add-task-form" onSubmit={handleSubmit}>
      <h3>Добавить задачу</h3>
      <div className="form-group">
        <label>Тема:</label>
        <input
          type="text"
          value={formData.topic}
          onChange={(e) => setFormData({ ...formData, topic: e.target.value })}
          required
        />
      </div>
      <div className="form-group">
        <label>Номер задачи:</label>
        <input
          type="number"
          value={formData.task_number}
          onChange={(e) => setFormData({ ...formData, task_number: parseInt(e.target.value) })}
          required
        />
      </div>
      <div className="form-group">
        <label>Тип экзамена:</label>
        <select
          value={formData.exam_type}
          onChange={(e) => setFormData({ ...formData, exam_type: e.target.value })}
        >
          <option value="ЕГЭ">ЕГЭ</option>
          <option value="ОГЭ">ОГЭ</option>
        </select>
      </div>
      <div className="form-group">
        <label>Содержание:</label>
        <textarea
          value={formData.content}
          onChange={(e) => setFormData({ ...formData, content: e.target.value })}
          rows={5}
          required
        />
      </div>
      <div className="form-group">
        <label>URL изображения (опционально):</label>
        <input
          type="text"
          value={formData.image_url}
          onChange={(e) => setFormData({ ...formData, image_url: e.target.value })}
        />
      </div>
      <div className="form-group">
        <label>Правильный ответ:</label>
        <input
          type="text"
          value={formData.correct_answer}
          onChange={(e) => setFormData({ ...formData, correct_answer: e.target.value })}
          required
        />
      </div>
      <div className="form-actions">
        <button type="submit">Создать</button>
        <button type="button" onClick={onClose}>Отмена</button>
      </div>
    </form>
  )
}

function VariantsTab() {
  const [showAddForm, setShowAddForm] = useState(false)

  const { data: variants, isLoading } = useQuery({
    queryKey: ['test-variants'],
    queryFn: async () => {
      const response = await apiClient.get('/test-variants')
      return response.data
    },
  })

  const { data: tasks } = useQuery({
    queryKey: ['tasks'],
    queryFn: async () => {
      const response = await apiClient.get('/tasks?limit=1000')
      return response.data
    },
  })

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => {
      await apiClient.delete(`/test-variants/${id}`)
    },
    onSuccess: () => {
      window.location.reload()
    },
  })

  const copyLink = (link: string) => {
    navigator.clipboard.writeText(`${window.location.origin}/test/${link}`)
    alert('Ссылка скопирована в буфер обмена!')
  }

  return (
    <div className="variants-tab">
      <div className="section-header">
        <h2>Управление вариантами</h2>
        <button onClick={() => setShowAddForm(!showAddForm)}>
          {showAddForm ? 'Отмена' : 'Создать вариант'}
        </button>
      </div>

      {showAddForm && (
        <AddVariantForm
          tasks={tasks || []}
          onClose={() => setShowAddForm(false)}
        />
      )}

      {isLoading ? (
        <div>Загрузка...</div>
      ) : (
        <div className="variants-list">
          {variants?.map((variant: TestVariant) => (
            <div key={variant.id} className="variant-card">
              <div className="variant-header">
                <h3>{variant.name}</h3>
                <span className="variant-type">{variant.exam_type}</span>
              </div>
              {variant.description && <p>{variant.description}</p>}
              <div className="variant-info">
                <span>Задач: {variant.tasks.length}</span>
                <button onClick={() => copyLink(variant.share_link)}>
                  Копировать ссылку
                </button>
                <button
                  className="delete-btn"
                  onClick={() => deleteMutation.mutate(variant.id)}
                >
                  Удалить
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function AddVariantForm({ tasks, onClose }: { tasks: Task[], onClose: () => void }) {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    exam_type: 'ЕГЭ',
    task_ids: [] as number[],
  })

  const createMutation = useMutation({
    mutationFn: async (data: typeof formData) => {
      await apiClient.post('/test-variants', data)
    },
    onSuccess: () => {
      onClose()
      window.location.reload()
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate(formData)
  }

  const toggleTask = (taskId: number) => {
    setFormData({
      ...formData,
      task_ids: formData.task_ids.includes(taskId)
        ? formData.task_ids.filter(id => id !== taskId)
        : [...formData.task_ids, taskId]
    })
  }

  const filteredTasks = tasks.filter(t => t.exam_type === formData.exam_type)

  return (
    <form className="add-variant-form" onSubmit={handleSubmit}>
      <h3>Создать вариант</h3>
      <div className="form-group">
        <label>Название:</label>
        <input
          type="text"
          value={formData.name}
          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          required
        />
      </div>
      <div className="form-group">
        <label>Описание:</label>
        <textarea
          value={formData.description}
          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
          rows={3}
        />
      </div>
      <div className="form-group">
        <label>Тип экзамена:</label>
        <select
          value={formData.exam_type}
          onChange={(e) => setFormData({ ...formData, exam_type: e.target.value, task_ids: [] })}
        >
          <option value="ЕГЭ">ЕГЭ</option>
          <option value="ОГЭ">ОГЭ</option>
        </select>
      </div>
      <div className="form-group">
        <label>Выберите задачи ({formData.task_ids.length} выбрано):</label>
        <div className="tasks-selector">
          {filteredTasks.map(task => (
            <label key={task.id} className="task-checkbox">
              <input
                type="checkbox"
                checked={formData.task_ids.includes(task.id)}
                onChange={() => toggleTask(task.id)}
              />
              <span>Задача {task.task_number}: {task.topic}</span>
            </label>
          ))}
        </div>
      </div>
      <div className="form-actions">
        <button type="submit" disabled={formData.task_ids.length === 0}>
          Создать
        </button>
        <button type="button" onClick={onClose}>Отмена</button>
      </div>
    </form>
  )
}

function ResultsTab({ selectedVariant, onVariantSelect }: {
  selectedVariant: number | null
  onVariantSelect: (id: number | null) => void
}) {
  const { data: variants } = useQuery({
    queryKey: ['test-variants'],
    queryFn: async () => {
      const response = await apiClient.get('/test-variants')
      return response.data
    },
  })

  const { data: attempts } = useQuery({
    queryKey: ['attempts', selectedVariant],
    queryFn: async () => {
      if (!selectedVariant) return []
      const response = await apiClient.get(`/test-attempts/variant/${selectedVariant}`)
      return response.data
    },
    enabled: !!selectedVariant,
  })

  return (
    <div className="results-tab">
      <h2>Результаты тестирования</h2>
      <div className="results-content">
        <div className="variants-sidebar">
          <h3>Варианты</h3>
          {variants?.map((variant: TestVariant) => (
            <button
              key={variant.id}
              className={selectedVariant === variant.id ? 'active' : ''}
              onClick={() => onVariantSelect(variant.id)}
            >
              {variant.name}
            </button>
          ))}
        </div>
        <div className="attempts-list">
          {selectedVariant ? (
            attempts?.length > 0 ? (
              attempts.map((attempt: TestAttempt) => (
                <AttemptCard key={attempt.id} attempt={attempt} />
              ))
            ) : (
              <div>Нет попыток для этого варианта</div>
            )
          ) : (
            <div>Выберите вариант для просмотра результатов</div>
          )}
        </div>
      </div>
    </div>
  )
}

function AttemptCard({ attempt }: { attempt: TestAttempt }) {
  const [showDetails, setShowDetails] = useState(false)
  const { data: details } = useQuery({
    queryKey: ['attempt-details', attempt.id],
    queryFn: async () => {
      const response = await apiClient.get(`/test-attempts/attempt/${attempt.id}/details`)
      return response.data
    },
    enabled: showDetails,
  })

  return (
    <div className="attempt-card">
      <div className="attempt-header" onClick={() => setShowDetails(!showDetails)}>
        <div>
          <strong>{attempt.student_name || 'Анонимный ученик'}</strong>
          <span className="attempt-date">
            {new Date(attempt.completed_at || attempt.started_at).toLocaleString('ru-RU')}
          </span>
        </div>
        <div className="attempt-score">
          {attempt.total_score} / {attempt.max_score}
        </div>
      </div>
      {showDetails && details && (
        <div className="attempt-details">
          <table className="results-table">
            <thead>
              <tr>
                <th>Задача</th>
                <th>Ответ ученика</th>
                <th>Правильный ответ</th>
                <th>Результат</th>
              </tr>
            </thead>
            <tbody>
              {details.answers.map((answer: any, index: number) => (
                <tr
                  key={answer.task_id}
                  className={answer.is_correct ? 'correct' : 'incorrect'}
                >
                  <td>Задача {index + 1}</td>
                  <td>{answer.student_answer || '—'}</td>
                  <td>{answer.correct_answer}</td>
                  <td>{answer.is_correct ? '✓' : '✗'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

