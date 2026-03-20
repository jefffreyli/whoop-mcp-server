from __future__ import annotations

from mcp.server.fastmcp import Context, FastMCP

from config import Settings

from .common import (
    HANDLED_WHOOP_ERRORS,
    build_client_for_request,
    build_error_message,
    score_value,
)


def register_strain_tools(mcp: FastMCP, settings: Settings) -> None:
    @mcp.tool(
        description=(
            "Get the current Whoop physiological cycle strain and related heart-rate "
            "metrics for today."
        )
    )
    async def get_strain(
        ctx: Context,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return strain and heart-rate metrics from the latest cycle."""
        try:
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                cycle = await client.get_latest_cycle()
            return "\n".join(
                [
                    "status: ok",
                    "tool: get_strain",
                    f"cycle_id: {cycle.get('id', 'n/a')}",
                    f"score_state: {cycle.get('score_state', 'UNKNOWN')}",
                    f"strain: {score_value(cycle, 'strain')}",
                    f"average_heart_rate_bpm: {score_value(cycle, 'average_heart_rate')}",
                    f"max_heart_rate_bpm: {score_value(cycle, 'max_heart_rate')}",
                    f"kilojoule: {score_value(cycle, 'kilojoule')}",
                    f"start: {cycle.get('start', 'n/a')}",
                    f"end: {cycle.get('end', 'in_progress')}",
                ]
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)
