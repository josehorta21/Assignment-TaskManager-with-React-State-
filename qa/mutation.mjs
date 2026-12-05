import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { cpSync, existsSync, mkdtempSync, mkdirSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const project = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const target = 'src/TaskManager.jsx';
const original = readFileSync(join(project, target), 'utf8');
const vitest = join(project, 'node_modules', 'vitest', 'vitest.mjs');
const suite = 'tests/TaskManager.test.jsx';
const regressionIds = Array.from({ length: 9 }, (_, index) => 'WB-' + String(index + 1).padStart(2, '0'));
const readJson = path => JSON.parse(readFileSync(path, 'utf8'));
const mutants = [
  ['M01', 'Accept whitespace-only titles', 'if (!trimmedTitle) return;', 'if (!title) return;'],
  ['M02', 'Store the untrimmed title', 'title: trimmedTitle,', 'title,'],
  ['M03', 'Retain the draft after adding a task', "setInputValue('');", 'setInputValue(title);'],
  ['M04', 'Derive row identity from the system clock', 'id: allocateId(),', 'id: Date.now(),'],
  ['M05', 'Toggle every row', 'task.id === id ? { ...task, completed: desiredCompleted } : task', '({ ...task, completed: desiredCompleted })'],
  ['M06', 'Submit during active text composition', 'isComposing || keyCode === 229', 'keyCode === 229'],
  ['M07', 'Ignore processing key code 229', 'isComposing || keyCode === 229', 'isComposing'],
];

function applyMutation(before, after) {
  if (original.split(before).length !== 2) {
    throw new Error('Source drift: expected exactly one occurrence of ' + JSON.stringify(before));
  }
  return original.replace(before, () => after);
}

function runSuite(source, label) {
  const dir = mkdtempSync(join(tmpdir(), 'task-manager-mutation-'));
  try {
    for (const name of ['src', 'tests', 'package.json', 'vite.config.js', 'vitest.config.js']) {
      cpSync(join(project, name), join(dir, name), { recursive: true });
    }
    symlinkSync(join(project, 'node_modules'), join(dir, 'node_modules'), 'junction');
    writeFileSync(join(dir, target), source);
    const resultPath = join(dir, 'result.json');
    const result = spawnSync(process.execPath, [vitest, 'run', suite, '--reporter=json', '--outputFile', resultPath], {
      cwd: dir, encoding: 'utf8', timeout: 60_000,
    });
    if (result.error || result.signal || ![0, 1].includes(result.status) || !existsSync(resultPath)) {
      throw new Error(label + ' runner error: ' + (result.error?.message || result.signal || result.stderr || result.stdout));
    }
    const report = readJson(resultPath);
    const assertions = report.testResults.flatMap(file => file.assertionResults);
    if (assertions.length === 0 || assertions.length !== report.numTotalTests
        || assertions.some(test => !['passed', 'failed'].includes(test.status))
        || report.testResults.some(file => !file.assertionResults.length)
        || /Unhandled Errors|unhandled error during the test run/i.test(result.stderr + result.stdout)) {
      throw new Error(label + ': incomplete or invalid test run.');
    }
    const tests = assertions.map(test => {
      const id = test.title.match(/^WB-\d+\b/)?.[0];
      if (!id) throw new Error(label + ': a test has no WB identifier: ' + test.title);
      return { id, status: test.status, failures: test.failureMessages.map(msg => msg.split('\n')[0]) };
    });
    if (new Set(tests.map(test => test.id)).size !== tests.length) throw new Error(label + ': repeated WB identifier.');
    const failed = tests.filter(test => test.status === 'failed');
    if ((failed.length > 0) !== (result.status === 1) || report.success !== (failed.length === 0)) {
      throw new Error(label + ': test assertions and runner exit disagree.');
    }
    return { tests, failed };
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

function assertionFailure(message) {
  // getBy* throws a Testing Library expectation error when a required element is absent.
  return /^(?:AssertionError:|TestingLibraryElementError: Unable to find)/.test(message);
}

if (!existsSync(vitest)) throw new Error('Run npm ci from the repository root first.');
const reference = runSuite(original, 'Reference');
if (reference.failed.length) throw new Error('The unchanged reference failed. Resolve it before scoring mutants.');
const expectedIds = reference.tests.map(test => test.id).sort().join(',');
if (expectedIds !== regressionIds.join(',')) throw new Error('The nine original regression IDs must all run.');
const outcomes = [];
for (const [id, change, before, after] of mutants) {
  const result = runSuite(applyMutation(before, after), id);
  if (result.tests.map(test => test.id).sort().join(',') !== expectedIds) throw new Error(id + ': test inventory changed.');
  const nonAssertions = result.failed.filter(test => !test.failures.length || !test.failures.every(assertionFailure));
  if (nonAssertions.length) throw new Error(id + ': an unexpected runtime failure prevents scoring: ' + JSON.stringify(nonAssertions));
  const killed = result.failed.length > 0;
  outcomes.push({ id, change, before, after, status: killed ? 'killed' : 'survived', failedAssertions: result.failed });
  console.log(id, killed ? 'killed by ' + result.failed.map(test => test.id).join(', ') : 'survived');
}

const killed = outcomes.filter(item => item.status === 'killed').length;
const evidence = {
  target, suite, sourceSha256: createHash('sha256').update(original).digest('hex'),
  node: process.version, vitest: readJson(join(project, 'node_modules', 'vitest', 'package.json')).version,
  reference: { status: 'passed', testIds: reference.tests.map(test => test.id) },
  applied: outcomes.length, killed, survived: outcomes.length - killed, scorePercent: 100 * killed / outcomes.length,
  mutants: outcomes,
};
const outputPath = process.argv[2] ? resolve(process.argv[2]) : join(project, 'qa', 'evidence', 'upgrade-mutations.json');
mkdirSync(dirname(outputPath), { recursive: true });
writeFileSync(outputPath, JSON.stringify(evidence, null, 2) + '\n');
console.log('Mutation score: ' + killed + '/' + outcomes.length);
if (killed !== outcomes.length) process.exitCode = 1;
