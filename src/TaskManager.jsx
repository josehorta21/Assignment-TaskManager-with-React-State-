import { useId, useLayoutEffect, useRef, useState } from 'react';
import { nextAvailableId, usePersistentTasks } from './usePersistentTasks';
import './TaskManager.css';

const filters = ['All', 'Pending', 'Completed'];

function matchesFilter(task, filter) {
  return filter === 'All' || task.completed === (filter === 'Completed');
}

function isComposing(event) {
  const { isComposing, keyCode } = event.nativeEvent;
  return isComposing || keyCode === 229;
}

function restoreTask(tasks, removal) {
  // A surviving neighbor anchors the old position even after intervening changes.
  const positions = new Map(tasks.map((task, index) => [task.id, index]));
  const successor = removal.after.find(id => positions.has(id));
  const predecessor = removal.before.find(id => positions.has(id));
  let index = 0;
  if (successor !== undefined) index = positions.get(successor);
  else if (predecessor !== undefined) index = positions.get(predecessor) + 1;

  const restored = { ...removal.task, id: nextAvailableId(tasks, removal.task.id) };
  return [...tasks.slice(0, index), restored, ...tasks.slice(index)];
}

function TaskManager() {
  const [tasks, setTasks, memoryOnly] = usePersistentTasks();
  const [inputValue, setInputValue] = useState('');
  const [filter, setFilter] = useState('All');
  const [editing, setEditing] = useState(null);
  const [draftTitle, setDraftTitle] = useState('');
  const [editError, setEditError] = useState(false);
  const [removal, setRemoval] = useState(null);
  const [announcement, setAnnouncement] = useState('');
  const [hiddenAddition, setHiddenAddition] = useState(null);
  const pendingFocus = useRef(null);
  const prefix = useId();
  const domId = key => prefix + '-' + key;
  const completedCount = tasks.filter(task => task.completed).length;
  const counts = { All: tasks.length, Pending: tasks.length - completedCount, Completed: completedCount };
  const visibleTasks = tasks.filter(task => matchesFilter(task, filter));

  useLayoutEffect(() => {
    // Another tab can remove an open editor or move its task outside this filter.
    if (editing !== null && !visibleTasks.some(task => task.id === editing)) {
      setEditing(null);
      setEditError(false);
      if (document.activeElement === document.body) {
        document.getElementById(domId('filter-' + filter))?.focus();
      }
    }
    if (!pendingFocus.current) return;
    const { target, select } = pendingFocus.current;
    pendingFocus.current = null;
    const control = document.getElementById(target);
    if (control) {
      control.focus();
      if (select) control.select();
    }
  });

  function focusOnRender(key, select = false) {
    pendingFocus.current = { target: domId(key), select };
  }

  function addTask(title) {
    const trimmedTitle = title.trim();
    if (!trimmedTitle) return;
    // The shared store allocates under its write lock so tabs cannot reuse a deleted identity.
    setTasks((previous, allocateId) => [...previous, {
      id: allocateId(),
      title: trimmedTitle,
      completed: false,
    }]);
    setInputValue('');
    setHiddenAddition(filter === 'Completed' ? trimmedTitle : null);
    setAnnouncement(`Added “${trimmedTitle}”.`);
    focusOnRender('new-task');
  }

  function toggleTaskCompletion(task) {
    if (filter !== 'All') {
      // Toggling in a filtered view removes the focused control from that view.
      document.getElementById(domId('filter-' + filter))?.focus();
    }
    const id = task.id;
    const desiredCompleted = !task.completed;
    setTasks(previous => previous.map(task =>
      task.id === id ? { ...task, completed: desiredCompleted } : task
    ));
    setAnnouncement(task.completed ? `Marked “${task.title}” pending.` : `Completed “${task.title}”.`);
  }

  function beginEdit(task) {
    setEditing(task.id);
    setDraftTitle(task.title);
    setEditError(false);
    focusOnRender('edit-title', true);
  }

  function closeEdit(id) {
    setEditing(null);
    setEditError(false);
    focusOnRender('edit-' + id);
  }

  function saveEdit(id) {
    const title = draftTitle.trim();
    if (!title) {
      setEditError(true);
      document.getElementById(domId('edit-title'))?.focus();
      return;
    }
    setTasks(previous => previous.map(task => task.id === id ? { ...task, title } : task));
    setAnnouncement(`Renamed task to “${title}”.`);
    closeEdit(id);
  }

  function removeTask(task) {
    setTasks(previous => previous.filter(item => item.id !== task.id), previous => {
      // Retain the actual removed version, including any edits committed by another tab.
      const index = previous.findIndex(item => item.id === task.id);
      if (index === -1) {
        setAnnouncement('This task was already removed.');
        document.getElementById(domId('filter-' + filter))?.focus();
        return;
      }
      const removed = previous[index];
      setRemoval({
        task: removed,
        before: previous.slice(0, index).reverse().map(item => item.id),
        after: previous.slice(index + 1).map(item => item.id),
      });
      setAnnouncement(`Deleted “${removed.title}”. Undo is available.`);
      focusOnRender('undo-deletion');
    });
  }

  function undoDeletion() {
    setTasks(previous => restoreTask(previous, removal));
    setAnnouncement(`Restored “${removal.task.title}”.`);
    setRemoval(null);
    focusOnRender('filter-' + filter);
  }

  function changeFilter(nextFilter) {
    setFilter(nextFilter);
    setHiddenAddition(null);
    // Both the filter buttons and the filtered-add notice reach this function.
    document.getElementById(domId('filter-' + nextFilter))?.focus();
  }

  const editInputId = domId('edit-title');
  const editErrorId = domId('edit-error');

  return (
    <main className="tm-container">
      <header className="tm-header">
        <div className="tm-brand"><span className="tm-brand-mark" aria-hidden="true" />Study workspace</div>
        <h1 className="tm-title">Task Manager</h1>
        {tasks.length > 0 && (
          <div className="tm-header-progress">
            <p className="tm-summary">
              {completedCount} of {tasks.length} task{tasks.length !== 1 ? 's' : ''} completed
            </p>
            <div className="tm-progress" aria-hidden="true">
              <span style={{ width: `${100 * completedCount / tasks.length}%` }} />
            </div>
          </div>
        )}
      </header>

      {memoryOnly && (
        <p className="tm-storage-warning" role="alert">
          Changes last only in this tab. Browser storage is unavailable.
        </p>
      )}
      <div className="tm-workspace">
        <section className="tm-compose" aria-labelledby={domId('compose-title')}>
          <h2 className="tm-form-title" id={domId('compose-title')}>Add a task</h2>
          <div className="tm-new-task">
            <label className="tm-field-label" htmlFor={domId('new-task')}>New task</label>
            <div className="tm-input-row">
              <input
                id={domId('new-task')} className="tm-input" type="text"
                placeholder="Enter a new task..." value={inputValue}
                onChange={event => setInputValue(event.target.value)}
                onKeyDown={event => {
                  if (event.key === 'Enter' && !isComposing(event)) {
                    event.preventDefault();
                    addTask(inputValue);
                  }
                }}
              />
              <button type="button" className="tm-add-button" onClick={() => addTask(inputValue)}>
                Add Task
              </button>
            </div>
            {hiddenAddition && (
              <div className="tm-filter-notice">
                <span>Added “{hiddenAddition}” to Pending.</span>
                <button type="button" onClick={() => changeFilter('Pending')}>Show pending tasks</button>
              </div>
            )}
          </div>
        </section>

        <section className="tm-board" aria-labelledby={domId('board-title')}>
          <h2 className="tm-board-title" id={domId('board-title')}>Task list</h2>
          <div className="tm-filters" role="group" aria-label="Filter tasks">
            {filters.map(name => (
              <button
                key={name} id={domId('filter-' + name)} type="button" className="tm-filter-button"
                aria-label={name} aria-pressed={filter === name}
                aria-describedby={domId('count-' + name)}
                onClick={() => changeFilter(name)}
              >
                {name} <span className="tm-filter-count" id={domId('count-' + name)}>{counts[name]}</span>
              </button>
            ))}
          </div>
          {visibleTasks.length === 0 ? (
            <p className="tm-empty">
              {tasks.length === 0 ? 'No tasks yet. Add your first task.' : `No ${filter.toLowerCase()} tasks.`}
            </p>
          ) : (
            <ul className="tm-list">
              {visibleTasks.map(task => (
                <li key={task.id} className={`tm-item${task.completed ? ' tm-item--done' : ''}`}>
                  {editing === task.id ? (
                    <div className="tm-editor">
                      <label htmlFor={editInputId} className="tm-field-label">Task title</label>
                      <input
                        id={editInputId} className="tm-edit-input" type="text" value={draftTitle}
                        aria-invalid={editError} aria-describedby={editError ? editErrorId : undefined}
                        onChange={event => { setDraftTitle(event.target.value); setEditError(false); }}
                        onKeyDown={event => {
                          if (isComposing(event)) return;
                          if (event.key === 'Enter') { event.preventDefault(); saveEdit(task.id); }
                          if (event.key === 'Escape') { event.preventDefault(); closeEdit(task.id); }
                        }}
                      />
                      {editError && <p id={editErrorId} className="tm-error" role="alert">Enter a task title.</p>}
                      <div className="tm-editor-actions">
                        <button type="button" className="tm-save-button" onClick={() => saveEdit(task.id)}>Save</button>
                        <button type="button" className="tm-cancel-button" onClick={() => closeEdit(task.id)}>Cancel</button>
                      </div>
                    </div>
                  ) : (
                    <>
                      <span className="tm-item-title">{task.title}</span>
                      <div className="tm-item-right">
                        <span className="tm-status">{task.completed ? '✅ Completed' : '🕐 Pending'}</span>
                        <div className="tm-row-actions">
                          <button
                            type="button" className={`tm-toggle-button${task.completed ? ' tm-toggle-button--undo' : ''}`}
                            onClick={() => toggleTaskCompletion(task)}
                          >{task.completed ? 'Undo' : 'Complete'}</button>
                          <button id={domId('edit-' + task.id)} type="button" className="tm-edit-button" onClick={() => beginEdit(task)}>Edit</button>
                          <button type="button" className="tm-delete-button" onClick={() => removeTask(task)}>Delete</button>
                        </div>
                      </div>
                    </>
                  )}
                </li>
              ))}
            </ul>
          )}
          {removal && (
            <div className="tm-notice">
              <span>Deleted “{removal.task.title}”.</span>
              <button id={domId('undo-deletion')} className="tm-restore-button" type="button" onClick={undoDeletion}>Undo deletion</button>
            </div>
          )}
        </section>
      </div>
      <span role="status" aria-live="polite" className="tm-sr-only">{announcement}</span>
    </main>
  );
}

export default TaskManager;
