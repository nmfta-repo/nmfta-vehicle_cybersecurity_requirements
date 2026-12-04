const PREVIEW_MARKER = '<!-- pr-html-preview -->';

function previewUrl(owner, repo, pullRequestNumber) {
  return `https://${owner}.github.io/${repo}/previews/pr-${pullRequestNumber}/`;
}

async function resolveWorkflowRun({ github, context, core }) {
  const run = context.payload.workflow_run;
  const { owner, repo } = context.repo;
  core.info(`Resolving pull requests for workflow run ${run.id}.`);

  const pulls = await github.paginate(
    github.rest.repos.listPullRequestsAssociatedWithCommit,
    { owner, repo, commit_sha: run.head_sha, per_page: 100 },
  );
  const matching = pulls.filter(pr =>
    pr.state === 'open'
      && pr.head.sha === run.head_sha
      && pr.head.ref === run.head_branch
  );

  if (matching.length === 0) {
    core.setOutput('count', '0');
    core.setOutput('pull_request_numbers', '[]');
    core.info('No open pull request still points to this build.');
    return;
  }

  const artifacts = await github.paginate(
    github.rest.actions.listWorkflowRunArtifacts,
    { owner, repo, run_id: run.id, per_page: 100 },
  );
  const artifact = artifacts
    .filter(item => item.name === 'html-pages' && !item.expired)
    .sort((a, b) => b.created_at.localeCompare(a.created_at))[0];
  if (!artifact) {
    core.setFailed('The successful build has no available html-pages artifact.');
    return;
  }

  core.setOutput('count', String(matching.length));
  core.setOutput(
    'pull_request_numbers',
    JSON.stringify(matching.map(pr => pr.number)),
  );
  core.setOutput('artifact_id', String(artifact.id));
  core.setOutput(
    'artifact_url',
    `${context.serverUrl}/${owner}/${repo}/actions/runs/${run.id}/artifacts/${artifact.id}`,
  );
}

async function commentPreview({
  github,
  context,
  pullRequestNumbers,
  commitSha,
  artifactUrl = '',
}) {
  const { owner, repo } = context.repo;
  for (const pullRequestNumber of pullRequestNumbers) {
    const preview = previewUrl(owner, repo, pullRequestNumber);
    const artifactLink = artifactUrl
      ? `\n\n[Build artifact fallback](${artifactUrl})`
      : '';
    const body = `${PREVIEW_MARKER}
**Live HTML preview:** [Open the rendered documentation](${preview})

Updated from commit \`${commitSha}\`. The preview is served directly by GitHub Pages.${artifactLink}`;

    const comments = await github.paginate(github.rest.issues.listComments, {
      owner,
      repo,
      issue_number: pullRequestNumber,
      per_page: 100,
    });
    const existing = comments.find(comment =>
      comment.user?.login === 'github-actions[bot]'
        && comment.body?.includes(PREVIEW_MARKER)
    );
    if (existing) {
      await github.rest.issues.updateComment({
        owner,
        repo,
        comment_id: existing.id,
        body,
      });
    } else {
      await github.rest.issues.createComment({
        owner,
        repo,
        issue_number: pullRequestNumber,
        body,
      });
    }
  }
}

module.exports = {
  PREVIEW_MARKER,
  commentPreview,
  previewUrl,
  resolveWorkflowRun,
};
