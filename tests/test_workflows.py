import unittest
from pathlib import Path


class WorkflowTest(unittest.TestCase):
    def test_ci_workflow_runs_lint_and_tests(self):
        workflow = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")

        self.assertIn("pull_request:", workflow)
        self.assertIn("workflow_call:", workflow)
        self.assertIn("pip install -r requirements-dev.txt", workflow)
        self.assertIn("ruff check .", workflow)
        self.assertIn("python -m pytest", workflow)
        self.assertIn("FORCE_JAVASCRIPT_ACTIONS_TO_NODE24: true", workflow)

    def test_scheduled_workflow_is_gated_by_quality_checks(self):
        workflow = Path(".github/workflows/friend_circle_lite.yml").read_text(encoding="utf-8")

        self.assertIn("quality-checks:", workflow)
        self.assertIn("uses: ./.github/workflows/ci.yml", workflow)
        self.assertIn("needs: quality-checks", workflow)
        self.assertIn("concurrency:", workflow)
        self.assertIn("timeout-minutes: 30", workflow)

    def test_github_action_schedule_runs_daily_at_0517_hong_kong_time(self):
        workflow = Path(".github/workflows/friend_circle_lite.yml").read_text(encoding="utf-8")

        self.assertIn('cron: "17 21 * * *"', workflow)
        self.assertIn("workflow_dispatch:", workflow)

    def test_github_actions_opt_into_node24_runtime(self):
        workflow_paths = [
            Path(".github/workflows/friend_circle_lite.yml"),
            Path(".github/workflows/deal_subscribe_issue.yml"),
            Path(".github/workflows/ci.yml"),
        ]

        for workflow_path in workflow_paths:
            with self.subTest(workflow=str(workflow_path)):
                workflow = workflow_path.read_text(encoding="utf-8")
                self.assertIn("FORCE_JAVASCRIPT_ACTIONS_TO_NODE24: true", workflow)

    def test_publish_workflow_skips_unchanged_page_tree(self):
        workflow = Path(".github/workflows/friend_circle_lite.yml").read_text(encoding="utf-8")

        self.assertIn('git fetch origin "$PAGE_BRANCH"', workflow)
        self.assertIn("git worktree add --detach pages FETCH_HEAD", workflow)
        self.assertIn("git -C pages diff --cached --quiet", workflow)
        self.assertIn('git -C pages push origin "HEAD:$PAGE_BRANCH"', workflow)
        self.assertNotIn("git push --force", workflow)
        self.assertIn("No static asset changes; skipping page branch update.", workflow)


if __name__ == "__main__":
    unittest.main()
