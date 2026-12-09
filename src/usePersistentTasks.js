import { useCallback, useEffect, useRef, useState } from 'react';

export const TASK_STORAGE_KEY = 'ad361.task-manager.v1';

function isTaskId(value) {
  return Number.isSafeInteger(value) && value > 0;
}

export function nextAvailableId(tasks, candidate) {
  const used = new Set(tasks.map(task => task.id));
  let id = isTaskId(candidate) ? candidate : 1;
  while (used.has(id)) id = id === Number.MAX_SAFE_INTEGER ? 1 : id + 1;
  return id;
}

function readSavedTasks() {
  try {
    const raw = globalThis.window.localStorage.getItem(TASK_STORAGE_KEY);
    if (raw === null) return { tasks: [], lastId: 0 };
    const value = JSON.parse(raw);
    if (value?.version !== 1 || !Array.isArray(value.tasks)) return null;

    const rows = value.tasks.filter(row =>
      typeof row?.title === 'string' && row.title.trim() && typeof row.completed === 'boolean'
    );
    // Reserve all valid IDs first so an earlier damaged row cannot take a later row's ID.
    const reserved = new Set(rows.map(row => row.id).filter(isTaskId));
    const seen = new Set();
    let replacement = 1;
    const tasks = rows.map(row => {
      let id = row.id;
      if (!isTaskId(id) || seen.has(id)) {
        while (reserved.has(replacement)) replacement++;
        id = replacement++;
      }
      seen.add(id);
      return { id, title: row.title.trim(), completed: row.completed };
    });
    const lastId = tasks.reduce((max, task) => Math.max(max, task.id),
      isTaskId(value.lastId) ? value.lastId : 0);
    return { tasks, lastId };
  } catch {
    // An unreadable or unknown-format entry belongs to its owner. Leave it untouched.
    return null;
  }
}

export function usePersistentTasks() {
  const [snapshot, renderSnapshot] = useState(() => {
    const saved = readSavedTasks();
    return saved ? { ...saved, memoryOnly: false } : { tasks: [], lastId: 0, memoryOnly: true };
  });
  const current = useRef(snapshot);

  const show = useCallback(next => {
    current.current = next;
    renderSnapshot(next);
  }, []);

  useEffect(() => {
    const refresh = event => {
      if (current.current.memoryOnly || (event?.key != null && event.key !== TASK_STORAGE_KEY)) return;
      // A delayed storage event can describe an older revision. Always read the live key.
      const saved = readSavedTasks();
      show(saved ? { ...saved, memoryOnly: false } : { ...current.current, memoryOnly: true });
    };
    globalThis.window.addEventListener('storage', refresh);
    refresh();
    return () => globalThis.window.removeEventListener('storage', refresh);
  }, [show]);

  const setTasks = useCallback((update, onApplied) => {
    const apply = () => {
      const saved = current.current.memoryOnly ? null : readSavedTasks();
      const previous = saved ?? current.current;
      let lastId = previous.lastId;
      const allocateId = () => {
        const candidate = lastId === Number.MAX_SAFE_INTEGER ? 1 : lastId + 1;
        lastId = nextAvailableId(previous.tasks, candidate);
        return lastId;
      };
      const tasks = typeof update === 'function' ? update(previous.tasks, allocateId) : update;
      lastId = tasks.reduce((max, task) => Math.max(max, task.id), lastId);
      let memoryOnly = saved === null;
      if (!memoryOnly) {
        try {
          globalThis.window.localStorage.setItem(TASK_STORAGE_KEY, JSON.stringify({ version: 1, lastId, tasks }));
        } catch {
          memoryOnly = true;
        }
      }
      show({ tasks, lastId, memoryOnly });
      onApplied?.(previous.tasks, tasks);
    };

    const locks = globalThis.window.navigator.locks;
    if (!locks || current.current.memoryOnly) {
      apply();
      return;
    }

    let acquired = false;
    return locks.request(TASK_STORAGE_KEY, () => {
      acquired = true;
      apply();
      // Firefox publishes localStorage writes at the end of the current task.
      // Keep the lock until that boundary before the next tab reads the snapshot.
      return new Promise(resolve => {
        const { port1, port2 } = new globalThis.MessageChannel();
        port1.onmessage = () => {
          port1.close();
          port2.close();
          resolve();
        };
        port2.postMessage(null);
      });
    }).catch(error => {
      if (acquired) throw error;
      apply();
    });
  }, [show]);

  return [snapshot.tasks, setTasks, snapshot.memoryOnly];
}
