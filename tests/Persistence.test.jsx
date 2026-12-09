import { act, cleanup, renderHook } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { nextAvailableId, TASK_STORAGE_KEY, usePersistentTasks } from '../src/usePersistentTasks.js';

const storage = window.localStorage;
const task = (id, title, completed = false) => ({ id, title, completed });
const encode = tasks => JSON.stringify({ version: 1, tasks });
const load = () => JSON.parse(storage.getItem(TASK_STORAGE_KEY)).tasks;

function add(title, candidate = 1) {
  return previous => [...previous, task(nextAvailableId(previous, candidate), title)];
}

function change(result, update) {
  act(() => { result.current[1](update); });
}

beforeEach(() => storage.clear());
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe('task persistence and identity', () => {
  it('PS-01 writes, reloads and preserves completion with a stable identifier', () => {
    const first = renderHook(usePersistentTasks);
    change(first.result, [task(4, 'Review', true)]);
    first.unmount();
    const second = renderHook(usePersistentTasks);
    expect(second.result.current[0]).toEqual([task(4, 'Review', true)]);
    expect(load()).toEqual(second.result.current[0]);
  });

  it.each([
    ['PS-02a', '{invalid'],
    ['PS-02b', '{"version":7,"tasks":[{"archive":"keep"}]}'],
    ['PS-02c', '{"version":1,"tasks":null}'],
  ])('%s preserves unreadable or unsupported entries through edits', (_id, original) => {
    storage.setItem(TASK_STORAGE_KEY, original);
    const { result } = renderHook(usePersistentTasks);
    expect(result.current[0]).toEqual([]);
    expect(result.current[2]).toBe(true);
    change(result, add('Temporary'));
    change(result, add('Still here'));
    expect(result.current[0].map(t => t.title)).toEqual(['Temporary', 'Still here']);
    expect(storage.getItem(TASK_STORAGE_KEY)).toBe(original);
  });

  it('PS-03 repairs duplicate and invalid IDs without changing bytes during load', () => {
    const original = encode([task(null, ' New '), task(1, 'First'), null,
      task(1, 'Duplicate', true), task(9, '  '), task(7, 'Hold'), task(5, 'Wrong', 'false')]);
    storage.setItem(TASK_STORAGE_KEY, original);
    const { result } = renderHook(usePersistentTasks);
    expect(result.current[0]).toEqual([task(2, 'New'), task(1, 'First'), task(3, 'Duplicate', true), task(7, 'Hold')]);
    expect(storage.getItem(TASK_STORAGE_KEY)).toBe(original);
    change(result, add('Another', 2));
    expect(load().map(t => t.id)).toEqual([2, 1, 3, 7, 4]);
  });

  it('PS-04 keeps the session usable when reads are denied', () => {
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => { throw new Error('storage denied'); });
    const write = vi.spyOn(Storage.prototype, 'setItem');
    const { result } = renderHook(usePersistentTasks);
    change(result, add('Plan'));
    change(result, add('Retest'));
    expect(result.current[0].map(t => t.title)).toEqual(['Plan', 'Retest']);
    expect(write).not.toHaveBeenCalled();
  });

  it('PS-05 keeps the prior data on write failure and retains subsequent session edits', () => {
    storage.setItem(TASK_STORAGE_KEY, encode([task(1, 'Existing')]));
    const { result } = renderHook(usePersistentTasks);
    const write = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('quota exceeded'); });
    expect(result.current[2]).toBe(false);
    change(result, add('Local one'));
    expect(result.current[2]).toBe(true);
    write.mockRestore();
    change(result, add('Local two'));
    act(() => window.dispatchEvent(new StorageEvent('storage', { key: TASK_STORAGE_KEY })));
    expect(result.current[0].map(t => t.title)).toEqual(['Existing', 'Local one', 'Local two']);
    expect(load().map(t => t.title)).toEqual(['Existing']);
  });

  it('PS-06 reads the live key on external changes or clear and ignores unrelated keys', () => {
    const { result } = renderHook(usePersistentTasks);
    storage.setItem(TASK_STORAGE_KEY, encode([task(3, 'Latest')]));
    act(() => window.dispatchEvent(new StorageEvent('storage', { key: 'another-key' })));
    expect(result.current[0]).toEqual([]);
    act(() => window.dispatchEvent(new StorageEvent('storage', { key: TASK_STORAGE_KEY, newValue: encode([]) })));
    expect(result.current[0]).toEqual([task(3, 'Latest')]);
    storage.clear();
    act(() => window.dispatchEvent(new StorageEvent('storage', { key: null })));
    expect(result.current[0]).toEqual([]);
  });

  it('PS-07 applies two queued client adds against the latest locked state', async () => {
    let queue = Promise.resolve();
    const request = vi.fn((_key, callback) => (queue = queue.then(callback)));
    vi.spyOn(window, 'navigator', 'get').mockReturnValue({ locks: { request } });
    // Model separate tabs: publish the writer's localStorage snapshot after this
    // task's promise reactions, when Firefox can make it visible to the next reader.
    const setItem = Storage.prototype.setItem;
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(function (key, value) {
      process.nextTick(() => setItem.call(this, key, value));
    });
    const first = renderHook(usePersistentTasks);
    const second = renderHook(usePersistentTasks);
    const onApplied = vi.fn();
    await act(async () => {
      await Promise.all([first.result.current[1](add('First')), second.result.current[1](add('Second'), onApplied)]);
    });
    expect(request.mock.calls.map(([key]) => key)).toEqual([TASK_STORAGE_KEY, TASK_STORAGE_KEY]);
    expect(load()).toEqual([task(1, 'First'), task(2, 'Second')]);
    expect(onApplied.mock.calls).toEqual([[[task(1, 'First')], load()]]);
  });

  it('PS-08 continues if the browser rejects a lock request', async () => {
    const request = vi.fn().mockRejectedValue(new Error('lock denied'));
    vi.spyOn(window, 'navigator', 'get').mockReturnValue({ locks: { request } });
    const { result } = renderHook(usePersistentTasks);
    await act(async () => { await result.current[1](add('Fallback')); });
    expect(load()).toEqual([task(1, 'Fallback')]);
  });

  it('PS-08b propagates updater errors without repeating the write under the lock', async () => {
    const request = vi.fn(async (_name, callback) => callback());
    vi.spyOn(window, 'navigator', 'get').mockReturnValue({ locks: { request } });
    const { result } = renderHook(usePersistentTasks);
    const update = vi.fn(() => { throw new Error('updater failure'); });
    await expect(result.current[1](update)).rejects.toThrow('updater failure');
    expect(update).toHaveBeenCalledTimes(1);
    expect(storage.getItem(TASK_STORAGE_KEY)).toBeNull();
  });

  it('PS-10 retains the highest issued ID after deletion and reload', () => {
    const addAllocated = title => (previous, allocateId) => [...previous, task(allocateId(), title)];
    const first = renderHook(usePersistentTasks);
    change(first.result, addAllocated('Gone'));
    const deletedId = first.result.current[0][0].id;
    change(first.result, () => []);
    first.unmount();
    const second = renderHook(usePersistentTasks);
    change(second.result, addAllocated('Different'));
    change(second.result, previous => previous.map(t => t.id === deletedId ? { ...t, completed: true } : t));
    expect(load()).toEqual([task(deletedId + 1, 'Different')]);
  });

  it('PS-11 wraps the saved highest ID and skips an occupied first ID', () => {
    storage.setItem(TASK_STORAGE_KEY, JSON.stringify({version: 1, lastId: Number.MAX_SAFE_INTEGER, tasks: [task(1, 'First')]}));
    const { result } = renderHook(usePersistentTasks);
    change(result, (previous, allocateId) => [...previous, task(allocateId(), 'Next')]);
    expect(load()).toEqual([task(1, 'First'), task(2, 'Next')]);
  });

  it('PS-09 wraps exhausted candidates and skips IDs held when a deletion is undone', () => {
    const occupied = [task(Number.MAX_SAFE_INTEGER, 'Last'), task(1, 'Replacement')];
    expect(nextAvailableId(occupied, Number.MAX_SAFE_INTEGER)).toBe(2);
    expect(nextAvailableId(occupied, 1)).toBe(2);
    expect(nextAvailableId(occupied, -1)).toBe(2);
  });
});
