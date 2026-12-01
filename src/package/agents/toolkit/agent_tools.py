"""Nơi DUY NHẤT liệt kê tool mà agent được dùng: thêm/bớt tool chỉ sửa ở đây."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass

from .validate_tool_names import validate_tool_names  # noqa: F401  (re-export)
from ...memory.memory_tool import MemoryTool
from ...corpus import ItemCorpus
from ...tools import SimilarTool, LookupTool, RankTool, SearchTool, FilterTool, SoftFilterTool
from ...tools.base import Tool


@dataclass
class AgentTools:
    item_cf: SimilarTool
    reco: RankTool
    query: LookupTool
    search: SearchTool
    sql: FilterTool
    memory: MemoryTool
    # Optional soft-constraint retrieval (agent.soft_filter.enabled). None = off:
    # the planner never sees the tool and the prompt block stays hidden.
    soft: SoftFilterTool | None = None

    def _exclude(self, tools: list[Tool], exclude_tools: Collection[str]) -> list[Tool]:
        if not exclude_tools:
            return tools
        return [t for t in tools if type(t).__name__ not in exclude_tools]

    def for_planner(self, exclude_tools: Collection[str] = ()) -> list[Tool]:
        tools: list[Tool] = [self.item_cf, self.reco, self.query, self.search, self.sql]
        if self.soft is not None:
            tools.append(self.soft)
        return self._exclude(tools, exclude_tools)

    def for_planner_memory(self, exclude_tools: Collection[str] = ()) -> list[Tool]:
        return [
            *self.for_planner(exclude_tools=exclude_tools),
            *self._exclude([self.memory], exclude_tools),
        ]
