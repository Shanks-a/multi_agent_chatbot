"""角色管理：预设角色切换"""

from typing import Optional

from prompts.roles import ROLE_PROMPTS, RoleConfig


class RoleManager:

    def __init__(self):
        self._current_role: Optional[str] = None

    @property
    def available_roles(self) -> list[str]:
        return list(ROLE_PROMPTS.keys())

    @property
    def current_role(self) -> Optional[str]:
        return self._current_role

    def get_role_config(self, role_name: str) -> RoleConfig:
        if role_name not in ROLE_PROMPTS:
            raise ValueError(f"未知角色: {role_name}")
        return ROLE_PROMPTS[role_name]

    def get_system_prompt(self, role_name: str) -> str:
        return self.get_role_config(role_name).system_prompt

    def switch_role(self, role_name: str) -> str:
        config = self.get_role_config(role_name)
        self._current_role = role_name
        return config.system_prompt

    def get_role_description(self, role_name: str) -> str:
        return self.get_role_config(role_name).description

    def get_current_config(self) -> Optional[RoleConfig]:
        if self._current_role and self._current_role in ROLE_PROMPTS:
            return ROLE_PROMPTS[self._current_role]
        return None
