import unittest

from multi_agent_system import DEFAULT_ROLE_SKILLS, MultiAgentWorkflow


class TestMultiAgentWorkflow(unittest.TestCase):
    def test_run_contains_all_artifacts(self) -> None:
        workflow = MultiAgentWorkflow()
        result = workflow.run("用户可以上传头像")

        self.assertIn("prd", result)
        self.assertIn("architecture", result)
        self.assertIn("implementation_plan", result)
        self.assertIn("test_report", result)

    def test_default_skills_loaded(self) -> None:
        workflow = MultiAgentWorkflow()
        result = workflow.run("用户可以上传头像")

        self.assertEqual(result["skills"]["product_manager"], DEFAULT_ROLE_SKILLS["product_manager"])
        self.assertEqual(result["skills"]["system_designer"], DEFAULT_ROLE_SKILLS["system_designer"])
        self.assertEqual(result["skills"]["developer"], DEFAULT_ROLE_SKILLS["developer"])
        self.assertEqual(result["skills"]["test_engineer"], DEFAULT_ROLE_SKILLS["test_engineer"])


if __name__ == "__main__":
    unittest.main()
