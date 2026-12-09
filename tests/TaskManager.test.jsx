import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import App from '../src/App.jsx';

beforeEach(() => window.localStorage.clear());
afterEach(cleanup);

const input = () => screen.getByRole('textbox');
const rows = () => screen.queryAllByRole('listitem');

function setTitle(value) {
  fireEvent.change(input(), { target: { value } });
}

function addByClick(title) {
  setTitle(title);
  fireEvent.click(screen.getByRole('button', { name: 'Add Task' }));
}

function expectSummary(text) {
  expect(screen.getByText(text).textContent.trim()).toBe(text);
}

describe('TaskManager state, rendering and event handlers', () => {
  it('WB-01 renders an empty collection with no progress summary', () => {
    render(<App />);
    expect(rows()).toHaveLength(0);
    expect(screen.getByText(/^No tasks yet\./)).toBeTruthy();
    expect(screen.queryByText(/of \d+ tasks? completed/)).toBeNull();
  });

  it('WB-02 takes the guard return for all-whitespace input', () => {
    render(<App />);
    addByClick('   ');
    expect(rows()).toHaveLength(0);
    expect(input().value).toBe('   ');
  });

  it('WB-03 takes the insertion path, trims a title and clears the input', () => {
    render(<App />);
    addByClick('  Read notes   ');
    const [row] = rows();
    expect(within(row).getByText('Read notes').textContent).toBe('Read notes');
    expect(within(row).getByRole('button', { name: 'Complete' })).toBeTruthy();
    expect(input().value).toBe('');
    expectSummary('0 of 1 task completed');
  });

  it('WB-04 reverses a single row and recounts both completion states', () => {
    render(<App />);
    addByClick('Study');
    const row = within(rows()[0]);
    fireEvent.click(row.getByRole('button', { name: 'Complete' }));
    expect(row.getByText(/Completed/)).toBeTruthy();
    expectSummary('1 of 1 task completed');
    fireEvent.click(row.getByRole('button', { name: 'Undo' }));
    expect(row.getByText(/Pending/)).toBeTruthy();
    expectSummary('0 of 1 task completed');
  });

  it('WB-05 iterates over three rows and changes only the matching middle row', () => {
    let time = 1700000000000;
    vi.spyOn(Date, 'now').mockImplementation(() => ++time);
    render(<App />);
    for (const title of ['Plan', 'Test', 'Retest']) addByClick(title);
    const [first, middle, last] = rows().map(row => within(row));
    fireEvent.click(middle.getByRole('button', { name: 'Complete' }));
    expect(first.getByText(/Pending/)).toBeTruthy();
    expect(middle.getByText(/Completed/)).toBeTruthy();
    expect(last.getByText(/Pending/)).toBeTruthy();
    expectSummary('1 of 3 tasks completed');
  });

  it('WB-06 preserves two independent rows when additions share a clock reading', () => {
    vi.spyOn(Date, 'now').mockReturnValue(1700000000000);
    render(<App />);
    addByClick('First');
    addByClick('Second');
    expect(rows()).toHaveLength(2);
    const [first, second] = rows().map(row => within(row));
    fireEvent.click(second.getByRole('button', { name: 'Complete' }));
    expect(first.queryByText(/Pending/)).toBeTruthy();
    expect(second.queryByText(/Completed/)).toBeTruthy();
    expectSummary('1 of 2 tasks completed');
    fireEvent.click(second.getByRole('button', { name: 'Undo' }));
    expectSummary('0 of 2 tasks completed');
    fireEvent.click(first.getByRole('button', { name: 'Complete' }));
    expect(first.getByText(/Completed/)).toBeTruthy();
    expect(second.queryByText(/Pending/)).toBeTruthy();
    expectSummary('1 of 2 tasks completed');
  });

  it('WB-07 keeps composed text until a separate Enter submits it', () => {
    render(<App />);
    setTitle('東京');
    fireEvent.keyDown(input(), { key: 'Enter', isComposing: true });
    expect(rows()).toHaveLength(0);
    expect(input().value).toBe('東京');
    fireEvent.keyDown(input(), { key: 'Enter', isComposing: false });
    expect(within(rows()[0]).getByText('東京')).toBeTruthy();
    expect(input().value).toBe('');
  });

  it('WB-08 ignores keys other than Enter and preserves the draft', () => {
    render(<App />);
    setTitle('Outline');
    fireEvent.keyDown(input(), { key: 'Escape' });
    expect(rows()).toHaveLength(0);
    expect(input().value).toBe('Outline');
  });

  it('WB-09 keeps the draft when the keyboard reports processing key code 229', () => {
    render(<App />);
    setTitle('明日');
    fireEvent.keyDown(input(), { key: 'Enter', keyCode: 229, isComposing: false });
    expect(rows()).toHaveLength(0);
    expect(input().value).toBe('明日');
  });
});
