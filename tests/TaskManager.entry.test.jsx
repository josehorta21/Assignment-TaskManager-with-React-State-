import { act, fireEvent, within } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';

const roots = vi.hoisted(() => []);
vi.mock('react-dom/client', async importOriginal => {
  const client = await importOriginal();
  return {
    ...client,
    createRoot(...args) {
      const root = client.createRoot(...args);
      roots.push(root);
      return root;
    },
  };
});

beforeEach(() => window.localStorage.clear());
afterEach(() => {
  act(() => roots.splice(0).forEach(root => root.unmount()));
  document.getElementById('root')?.remove();
});

it('WB-18 mounts through the real entry point and adds exactly once in Strict Mode', async () => {
  const container = document.createElement('div');
  container.id = 'root';
  document.body.append(container);
  await act(async () => { await import('../src/main.jsx'); });
  const ui = within(container);
  expect(ui.getByRole('heading', { name: /Task Manager/ })).toBeTruthy();
  const field = ui.getByRole('textbox', { name: 'New task' });
  fireEvent.change(field, { target: { value: 'Live task' } });
  fireEvent.click(ui.getByRole('button', { name: 'Add Task' }));
  expect(ui.getAllByRole('listitem')).toHaveLength(1);
  expect(ui.getByText('0 of 1 task completed')).toBeTruthy();
});
