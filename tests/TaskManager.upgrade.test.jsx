import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import App from '../src/App.jsx';
import { TASK_STORAGE_KEY } from '../src/usePersistentTasks.js';

beforeEach(() => window.localStorage.clear());
afterEach(cleanup);

function submitTask(title) {
  const input = screen.getByRole('textbox', { name: 'New task' });
  fireEvent.change(input, { target: { value: title } });
  fireEvent.click(screen.getByRole('button', { name: 'Add Task' }));
}

function task(title) {
  const items = screen.getAllByRole('listitem');
  const match = items.find(item => within(item).queryByText(title, { exact: true }));
  expect(match, 'expected a row titled ' + title).toBeTruthy();
  return within(match);
}

function titles() {
  return screen.queryAllByRole('listitem').map(row => row.querySelector('.tm-item-title').textContent);
}

function rowAction(title, action) {
  fireEvent.click(task(title).getByRole('button', { name: action, exact: true }));
}

function selectFilter(name) {
  const group = within(screen.getByRole('group', { name: 'Filter tasks' }));
  const filter = group.getByRole('button', { name, exact: true });
  fireEvent.click(filter);
  expect(filter.getAttribute('aria-pressed')).toBe('true');
  return group;
}

function editValue(value) {
  const field = screen.getByRole('textbox', { name: 'Task title' });
  fireEvent.change(field, { target: { value } });
  return field;
}

function undoRemoval() {
  fireEvent.click(screen.getByRole('button', { name: 'Undo deletion' }));
}

describe('Task editing, filtered lists and recovery', () => {
  it('WB-10 rejects an empty rename and saves the trimmed replacement to its row', () => {
    render(<App />);
    submitTask('First');
    submitTask('Second');
    rowAction('First', 'Complete');
    rowAction('First', 'Edit');
    editValue('   ');
    fireEvent.click(screen.getByRole('button', { name: 'Save' }));
    expect(screen.getByRole('alert').textContent.trim().length).toBeGreaterThan(0);
    expect(screen.getByRole('textbox', { name: 'Task title' }).value).toBe('   ');
    editValue('  Revised first  ');
    fireEvent.click(screen.getByRole('button', { name: 'Save' }));
    expect(titles()).toEqual(['Revised first', 'Second']);
    expect(task('Revised first').getByRole('button', { name: 'Undo' })).toBeTruthy();
    expect(screen.getByText('1 of 2 tasks completed')).toBeTruthy();
  });

  it('WB-11 cancels edits through Escape and the explicit Cancel button', () => {
    render(<App />);
    submitTask('Study');
    for (const method of ['Escape', 'Cancel']) {
      rowAction('Study', 'Edit');
      const field = editValue('Discard this');
      if (method === 'Escape') fireEvent.keyDown(field, { key: 'Escape' });
      else fireEvent.click(screen.getByRole('button', { name: 'Cancel' }));
      expect(screen.queryByRole('textbox', { name: 'Task title' })).toBeNull();
      expect(titles()).toEqual(['Study']);
    }
  });

  it('WB-12 moves rows between filters and keeps totals for the whole list', () => {
    render(<App />);
    submitTask('Keep pending');
    submitTask('Move');
    selectFilter('Completed');
    expect(screen.getByText('No completed tasks.')).toBeTruthy();
    selectFilter('Pending');
    expect(titles()).toEqual(['Keep pending', 'Move']);
    rowAction('Move', 'Complete');
    expect(titles()).toEqual(['Keep pending']);
    expect(screen.getByText('1 of 2 tasks completed')).toBeTruthy();
    const group = selectFilter('Completed');
    expect(group.getByRole('button', { name: 'Pending', exact: true }).getAttribute('aria-pressed')).toBe('false');
    expect(titles()).toEqual(['Move']);
    rowAction('Move', 'Undo');
    expect(screen.getByText('No completed tasks.')).toBeTruthy();
    selectFilter('All');
    expect(titles()).toEqual(['Keep pending', 'Move']);
  });

  it('WB-13 shows the pending-filter empty state after completing the last pending row', () => {
    render(<App />);
    submitTask('Only task');
    selectFilter('Pending');
    rowAction('Only task', 'Complete');
    expect(screen.getByText('No pending tasks.')).toBeTruthy();
    expect(screen.getByText('1 of 1 task completed')).toBeTruthy();
    selectFilter('Completed');
    expect(titles()).toEqual(['Only task']);
  });

  it('WB-14 restores a deleted middle row in its original order and completion state', () => {
    render(<App />);
    for (const title of ['First', 'Middle', 'Last']) submitTask(title);
    rowAction('Middle', 'Complete');
    rowAction('Middle', 'Delete');
    expect(titles()).toEqual(['First', 'Last']);
    expect(screen.getByText('0 of 2 tasks completed')).toBeTruthy();
    undoRemoval();
    expect(titles()).toEqual(['First', 'Middle', 'Last']);
    expect(task('Middle').getByRole('button', { name: 'Undo' })).toBeTruthy();
    expect(screen.getByText('1 of 3 tasks completed')).toBeTruthy();
    expect(screen.queryByRole('button', { name: 'Undo deletion' })).toBeNull();
  });

  it('WB-15 supersedes an older removal and restores only the most recent one', () => {
    render(<App />);
    for (const title of ['First', 'Middle', 'Last']) submitTask(title);
    rowAction('First', 'Delete');
    rowAction('Last', 'Delete');
    undoRemoval();
    expect(titles()).toEqual(['Middle', 'Last']);
    expect(screen.queryByRole('button', { name: 'Undo deletion' })).toBeNull();
  });

  it('WB-16 remounts with saved edits and keeps newly added rows independent', () => {
    const mount = render(<App />);
    submitTask('Outline');
    submitTask('Slides');
    rowAction('Outline', 'Edit');
    const editor = editValue('New outline');
    fireEvent.keyDown(editor, { key: 'Enter' });
    rowAction('New outline', 'Complete');
    rowAction('Slides', 'Delete');
    mount.unmount();

    render(<App />);
    expect(titles()).toEqual(['New outline']);
    expect(task('New outline').getByRole('button', { name: 'Undo' })).toBeTruthy();
    submitTask('New row');
    expect(titles()).toEqual(['New outline', 'New row']);
    rowAction('New row', 'Complete');
    expect(screen.getByText('2 of 2 tasks completed')).toBeTruthy();
    rowAction('New outline', 'Undo');
    expect(task('New row').getByRole('button', { name: 'Undo' })).toBeTruthy();
    expect(screen.getByText('1 of 2 tasks completed')).toBeTruthy();
  });

  it('WB-17 keeps edits in the input during composition and commits on a later Enter', () => {
    render(<App />);
    submitTask('Existing');
    rowAction('Existing', 'Edit');
    const field = editValue('東京');
    fireEvent.keyDown(field, { key: 'Enter', isComposing: true });
    expect(screen.getByRole('textbox', { name: 'Task title' }).value).toBe('東京');
    fireEvent.keyDown(field, { key: 'Enter', isComposing: false });
    expect(titles()).toEqual(['東京']);
  });

  it('WB-19 keeps the Completed view selected when a newly added task is pending', () => {
    render(<App />);
    submitTask('Already done');
    rowAction('Already done', 'Complete');
    selectFilter('Completed');
    submitTask('New work');
    expect(titles()).toEqual(['Already done']);
    expect(screen.getByText('1 of 2 tasks completed')).toBeTruthy();
    const group = within(screen.getByRole('group', { name: 'Filter tasks' }));
    expect(group.getByRole('button', { name: 'Completed', exact: true }).getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(screen.getByRole('button', { name: 'Show pending tasks' }));
    expect(group.getByRole('button', { name: 'Pending', exact: true }).getAttribute('aria-pressed')).toBe('true');
    expect(titles()).toEqual(['New work']);
  });

  it('WB-20 moves keyboard focus to a usable control after editing, deletion and undo', () => {
    render(<App />);
    submitTask('Focus check');
    rowAction('Focus check', 'Edit');
    const field = screen.getByRole('textbox', { name: 'Task title' });
    expect(document.activeElement).toBe(field);
    expect([field.selectionStart, field.selectionEnd]).toEqual([0, 'Focus check'.length]);
    fireEvent.keyDown(field, { key: 'Escape' });
    expect(document.activeElement).toBe(task('Focus check').getByRole('button', { name: 'Edit' }));
    rowAction('Focus check', 'Delete');
    expect(document.activeElement).toBe(screen.getByRole('button', { name: 'Undo deletion' }));
    undoRemoval();
    const group = within(screen.getByRole('group', { name: 'Filter tasks' }));
    expect(document.activeElement).toBe(group.getByRole('button', { name: 'All', exact: true }));
    expect(titles()).toEqual(['Focus check']);
  });

  it('WB-21 honors a stale Complete button when another tab already completed that row', () => {
    render(<App />);
    submitTask('Shared row');
    const staleButton = task('Shared row').getByRole('button', { name: 'Complete' });
    const saved = JSON.parse(window.localStorage.getItem(TASK_STORAGE_KEY));
    saved.tasks[0].completed = true;
    // The other tab has committed. Its queued storage event has not refreshed this tab yet.
    window.localStorage.setItem(TASK_STORAGE_KEY, JSON.stringify(saved));
    fireEvent.click(staleButton);
    expect(task('Shared row').queryByText(/Completed/)).toBeTruthy();
    expect(screen.getByText('1 of 1 task completed')).toBeTruthy();
    expect(JSON.parse(window.localStorage.getItem(TASK_STORAGE_KEY)).tasks[0].completed).toBe(true);
  });

  it('WB-22 closes a removed editor and a filtered-out editor without losing keyboard focus', () => {
    render(<App />);
    submitTask('First');
    submitTask('Second');
    rowAction('First', 'Edit');
    editValue('Unsubmitted draft');
    selectFilter('Completed');
    expect(screen.queryByRole('textbox', { name: 'Task title' })).toBeNull();
    const group = within(screen.getByRole('group', { name: 'Filter tasks' }));
    expect(document.activeElement).toBe(group.getByRole('button', { name: 'Completed', exact: true }));

    selectFilter('All');
    rowAction('First', 'Edit');
    const saved = JSON.parse(window.localStorage.getItem(TASK_STORAGE_KEY));
    saved.tasks = saved.tasks.filter(item => item.title !== 'First');
    window.localStorage.setItem(TASK_STORAGE_KEY, JSON.stringify(saved));
    fireEvent(window, new StorageEvent('storage', { key: TASK_STORAGE_KEY }));
    expect(titles()).toEqual(['Second']);
    expect(screen.queryByRole('textbox', { name: 'Task title' })).toBeNull();
    expect(document.activeElement).toBe(group.getByRole('button', { name: 'All', exact: true }));
  });

  it('WB-23 preserves an unreadable external revision and clearly reports session-only edits', () => {
    render(<App />);
    submitTask('Prior row');
    window.localStorage.setItem(TASK_STORAGE_KEY, '{broken');
    fireEvent(window, new StorageEvent('storage', { key: TASK_STORAGE_KEY }));
    expect(screen.getByRole('alert').textContent).toMatch(/only in this tab/i);
    submitTask('Local row');
    expect(titles()).toEqual(['Prior row', 'Local row']);
    expect(window.localStorage.getItem(TASK_STORAGE_KEY)).toBe('{broken');
  });

  it('WB-24 restores the actual committed row after another tab edits just before deletion', () => {
    render(<App />);
    submitTask('Stale title');
    const oldDelete = task('Stale title').getByRole('button', { name: 'Delete' });
    const saved = JSON.parse(window.localStorage.getItem(TASK_STORAGE_KEY));
    saved.tasks[0].title = 'Latest title';
    saved.tasks[0].completed = true;
    window.localStorage.setItem(TASK_STORAGE_KEY, JSON.stringify(saved));
    fireEvent.click(oldDelete);
    expect(screen.queryAllByRole('listitem')).toHaveLength(0);
    undoRemoval();
    expect(titles()).toEqual(['Latest title']);
    expect(task('Latest title').getByRole('button', { name: 'Undo' })).toBeTruthy();
  });

  it('WB-25 keeps the prior undo ticket if another tab already removed the targeted row', () => {
    render(<App />);
    submitTask('Locally removed');
    submitTask('Remotely removed');
    rowAction('Locally removed', 'Delete');
    const staleDelete = task('Remotely removed').getByRole('button', { name: 'Delete' });
    const saved = JSON.parse(window.localStorage.getItem(TASK_STORAGE_KEY));
    saved.tasks = [];
    window.localStorage.setItem(TASK_STORAGE_KEY, JSON.stringify(saved));
    fireEvent.click(staleDelete);
    expect(screen.queryAllByRole('listitem')).toHaveLength(0);
    undoRemoval();
    expect(titles()).toEqual(['Locally removed']);
  });
});
