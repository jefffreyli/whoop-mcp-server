from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from config import Settings

from .historical import register_historical_tools
from .recovery import register_recovery_tools
from .sleep import register_sleep_tools
from .strain import register_strain_tools
from .user import register_user_tools
from .workout import register_workout_tools


def register_tools(mcp: FastMCP, settings: Settings) -> None:
    register_recovery_tools(mcp, settings)
    register_sleep_tools(mcp, settings)
    register_strain_tools(mcp, settings)
    register_user_tools(mcp, settings)
    register_workout_tools(mcp, settings)
    register_historical_tools(mcp, settings)


__all__ = ["register_tools"]
