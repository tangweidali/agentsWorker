from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List
import argparse
import json


DEFAULT_ROLE_SKILLS: Dict[str, List[str]] = {
    "product_manager": [
        "需求澄清",
        "用户故事拆解",
        "优先级排序",
        "验收标准定义",
    ],
    "system_designer": [
        "架构设计",
        "模块边界划分",
        "数据模型设计",
        "接口契约定义",
    ],
    "developer": [
        "功能实现",
        "编码规范",
        "单元测试",
        "性能优化",
    ],
    "test_engineer": [
        "测试计划制定",
        "测试用例设计",
        "回归测试",
        "缺陷追踪",
    ],
}


@dataclass
class AgentOutput:
    role: str
    artifact_type: str
    content: Dict[str, object]


@dataclass
class RoleAgent:
    role_name: str
    skills: List[str]

    def execute(self, task_input: Dict[str, object]) -> AgentOutput:
        requirement = str(task_input.get("requirement", "")).strip()

        if self.role_name == "product_manager":
            return AgentOutput(
                role=self.role_name,
                artifact_type="prd",
                content={
                    "problem": requirement,
                    "user_story": f"作为用户，我希望{requirement}，以便获得更好的使用体验。",
                    "acceptance_criteria": [
                        "功能可被用户在界面入口发现",
                        "核心流程操作步骤不超过 3 步",
                        "异常场景有明确提示",
                    ],
                },
            )

        if self.role_name == "system_designer":
            prd = task_input.get("prd", {})
            return AgentOutput(
                role=self.role_name,
                artifact_type="architecture",
                content={
                    "context": prd,
                    "components": ["API 网关", "业务服务", "对象存储", "用户中心"],
                    "api_contract": {
                        "endpoint": "/api/v1/profile/avatar",
                        "method": "POST",
                        "request": ["user_id", "image_file"],
                        "response": ["avatar_url", "updated_at"],
                    },
                },
            )

        if self.role_name == "developer":
            architecture = task_input.get("architecture", {})
            return AgentOutput(
                role=self.role_name,
                artifact_type="implementation_plan",
                content={
                    "context": architecture,
                    "tasks": [
                        "实现头像上传接口",
                        "接入对象存储 SDK",
                        "更新用户资料服务中的头像字段",
                        "补充单元测试与集成测试",
                    ],
                    "done_definition": ["代码合并", "测试通过", "文档更新"],
                },
            )

        if self.role_name == "test_engineer":
            impl_plan = task_input.get("implementation_plan", {})
            return AgentOutput(
                role=self.role_name,
                artifact_type="test_report",
                content={
                    "context": impl_plan,
                    "test_plan": ["功能测试", "接口测试", "异常测试", "回归测试"],
                    "test_cases": [
                        "上传合法图片返回 200 且头像地址可访问",
                        "上传超大文件返回 413",
                        "未登录调用接口返回 401",
                    ],
                },
            )

        return AgentOutput(
            role=self.role_name,
            artifact_type="unknown",
            content={"message": "未定义角色处理逻辑"},
        )


class MultiAgentWorkflow:
    def __init__(self, role_skills: Dict[str, List[str]] | None = None) -> None:
        skills = role_skills or DEFAULT_ROLE_SKILLS
        self.pm = RoleAgent("product_manager", skills["product_manager"])
        self.architect = RoleAgent("system_designer", skills["system_designer"])
        self.developer = RoleAgent("developer", skills["developer"])
        self.tester = RoleAgent("test_engineer", skills["test_engineer"])

    def run(self, requirement: str) -> Dict[str, Dict[str, object]]:
        input_payload = {"requirement": requirement}

        prd = self.pm.execute(input_payload)
        architecture = self.architect.execute({"prd": prd.content, "requirement": requirement})
        implementation = self.developer.execute(
            {"architecture": architecture.content, "requirement": requirement}
        )
        test_report = self.tester.execute(
            {"implementation_plan": implementation.content, "requirement": requirement}
        )

        return {
            "prd": prd.content,
            "architecture": architecture.content,
            "implementation_plan": implementation.content,
            "test_report": test_report.content,
            "skills": {
                "product_manager": self.pm.skills,
                "system_designer": self.architect.skills,
                "developer": self.developer.skills,
                "test_engineer": self.tester.skills,
            },
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a multi-agent software delivery workflow.")
    parser.add_argument("--requirement", required=True, help="业务需求描述")
    args = parser.parse_args()

    workflow = MultiAgentWorkflow()
    result = workflow.run(args.requirement)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
