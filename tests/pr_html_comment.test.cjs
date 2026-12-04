const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const {
  PREVIEW_MARKER,
  commentPreview,
  previewUrl,
  resolveWorkflowRun,
} = require('../scripts/pr_html_preview.cjs');

const run = { id: 12, head_sha: 'abc123', head_branch: 'feature' };
const pull = {
  number: 58,
  state: 'open',
  base: { ref: 'stack-parent' },
  head: { ref: 'feature', sha: 'abc123' },
};

async function resolve({
  pulls = [pull],
  artifacts = [{
    id: 42,
    name: 'html-pages',
    expired: false,
    created_at: '2026-01-01',
  }],
} = {}) {
  const outputs = {};
  const failures = [];
  const github = {
    rest: {
      repos: { listPullRequestsAssociatedWithCommit: async () => pulls },
      actions: { listWorkflowRunArtifacts: async () => artifacts },
    },
    paginate: (method, params) => method(params),
  };
  const context = {
    payload: { workflow_run: run },
    repo: { owner: 'org', repo: 'repo' },
    serverUrl: 'https://github.com',
  };
  const core = {
    info: () => {},
    setFailed: message => failures.push(message),
    setOutput: (name, value) => { outputs[name] = value; },
  };
  await resolveWorkflowRun({ github, context, core });
  return { failures, outputs };
}

test('resolves a stacked PR and the latest HTML artifact', async () => {
  const { failures, outputs } = await resolve();
  assert.deepEqual(failures, []);
  assert.equal(outputs.count, '1');
  assert.deepEqual(JSON.parse(outputs.pull_request_numbers), [58]);
  assert.match(outputs.artifact_url, /\/artifacts\/42$/);
});

test('ignores stale, closed, and unrelated pull requests', async () => {
  const pulls = [
    { ...pull, head: { ...pull.head, sha: 'newer' } },
    { ...pull, state: 'closed' },
    { ...pull, head: { ...pull.head, ref: 'other' } },
  ];
  const { outputs } = await resolve({ pulls });
  assert.equal(outputs.count, '0');
  assert.equal(outputs.pull_request_numbers, '[]');
});

test('fails explicitly when the HTML artifact is unavailable', async () => {
  const { failures } = await resolve({
    artifacts: [{
      id: 42,
      name: 'html-pages',
      expired: true,
      created_at: '2026-01-01',
    }],
  });
  assert.equal(failures.length, 1);
});

async function comment({ comments = [] } = {}) {
  const created = [];
  const updated = [];
  const github = {
    rest: {
      issues: {
        listComments: async () => comments,
        createComment: async params => created.push(params),
        updateComment: async params => updated.push(params),
      },
    },
    paginate: (method, params) => method(params),
  };
  const context = { repo: { owner: 'org', repo: 'repo' } };
  await commentPreview({
    github,
    context,
    pullRequestNumbers: [58],
    commitSha: 'abc123',
    artifactUrl: 'https://github.com/org/repo/actions/runs/12/artifacts/42',
  });
  return { created, updated };
}

test('comments a directly browsable preview URL', async () => {
  const { created } = await comment();
  assert.equal(created.length, 1);
  assert.equal(created[0].issue_number, 58);
  assert.match(created[0].body, /commit `abc123`/);
  assert.match(created[0].body, /https:\/\/org\.github\.io\/repo\/previews\/pr-58\//);
  assert.match(created[0].body, /\/artifacts\/42/);
});

test('updates its own prior preview comment', async () => {
  const existing = {
    id: 99,
    user: { login: 'github-actions[bot]' },
    body: PREVIEW_MARKER,
  };
  const { created, updated } = await comment({ comments: [existing] });
  assert.equal(created.length, 0);
  assert.equal(updated.length, 1);
  assert.equal(updated[0].comment_id, 99);
});

test('does not trust another user to suppress the preview comment', async () => {
  const existing = {
    id: 100,
    user: { login: 'someone' },
    body: PREVIEW_MARKER,
  };
  assert.equal((await comment({ comments: [existing] })).created.length, 1);
});

test('publish workflows deploy previews while preserving the main site', () => {
  const publish = fs.readFileSync(
    path.join(__dirname, '../.github/workflows/publish.yml'),
    'utf8',
  );
  const trusted = fs.readFileSync(
    path.join(__dirname, '../.github/workflows/pr-html-comment.yml'),
    'utf8',
  );
  assert.match(publish, /previews\/pr-\$PULL_NUMBER/);
  assert.match(publish, /! -name previews/);
  assert.match(
    publish,
    /git -C \.gh-pages add -A -- "previews\/pr-\$PULL_NUMBER"/,
  );
  assert.doesNotMatch(publish, /git -C \.gh-pages add -A "\$target"/);
  assert.match(trusted, /actions\/download-artifact@v4/);
  assert.match(trusted, /previews\/pr-\$pull_number/);
  assert.equal(
    previewUrl('org', 'repo', 58),
    'https://org.github.io/repo/previews/pr-58/',
  );
});
