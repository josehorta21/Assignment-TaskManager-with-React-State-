import { useRef, useState } from 'react';
import './TaskManager.css';

function TaskManager() {
  // State initialized with an empty array — each task has id, title, and completed
  const [tasks, setTasks] = useState([]);
  const nextTaskId = useRef(1);

  // Controlled input state for the new task title
  const [inputValue, setInputValue] = useState('');

  // Adds a new task to the tasks array immutably using the spread operator
  const addTask = (title) => {
    const trimmedTitle = title.trim();
    if (!trimmedTitle) return;

    const newTask = {
      id: nextTaskId.current,
      title: trimmedTitle,
      completed: false,
    };

    nextTaskId.current += 1;
    setTasks((prevTasks) => [...prevTasks, newTask]);
    setInputValue('');
  };

  // Toggles the completed status of a task by id — updates the array immutably using .map()
  const toggleTaskCompletion = (id) => {
    setTasks((prevTasks) =>
      prevTasks.map((task) =>
        task.id === id ? { ...task, completed: !task.completed } : task
      )
    );
  };

  const handleAddClick = () => {
    addTask(inputValue);
  };

  const handleKeyDown = (e) => {
    if (e.key !== 'Enter') return;
    const { isComposing, keyCode } = e.nativeEvent;
    // Some input methods signal ongoing composition with the processing key code.
    if (isComposing || keyCode === 229) return;
    addTask(inputValue);
  };

  const completedCount = tasks.filter((t) => t.completed).length;

  return (
    <div className="tm-container">
      <h1 className="tm-title">📝 Task Manager</h1>

      {/* Progress summary */}
      {tasks.length > 0 && (
        <p className="tm-summary">
          {completedCount} of {tasks.length} task{tasks.length !== 1 ? 's' : ''} completed
        </p>
      )}

      {/* Input section */}
      <div className="tm-input-row">
        <input
          type="text"
          className="tm-input"
          placeholder="Enter a new task..."
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button className="tm-add-button" onClick={handleAddClick}>
          Add Task
        </button>
      </div>

      {/* Task list */}
      {tasks.length === 0 ? (
        <p className="tm-empty">No tasks yet. Add one above!</p>
      ) : (
        <ul className="tm-list">
          {tasks.map((task) => (
            <li key={task.id} className={`tm-item ${task.completed ? 'tm-item--done' : ''}`}>
              <span className="tm-item-title">{task.title}</span>
              <div className="tm-item-right">
                <span className="tm-status">
                  {task.completed ? '✅ Completed' : '🕐 Pending'}
                </span>
                <button
                  className={`tm-toggle-button ${task.completed ? 'tm-toggle-button--undo' : ''}`}
                  onClick={() => toggleTaskCompletion(task.id)}
                >
                  {task.completed ? 'Undo' : 'Complete'}
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default TaskManager;
