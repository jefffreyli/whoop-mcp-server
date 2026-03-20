from __future__ import annotations

from mcp.server.fastmcp import Context, FastMCP

from config import Settings

from .common import (
    HANDLED_WHOOP_ERRORS,
    build_client_for_request,
    build_error_message,
    format_milli_to_hours,
)


def register_sleep_tools(mcp: FastMCP, settings: Settings) -> None:
    @mcp.tool(
        description=(
            "Get last night's Whoop sleep details including sleep performance, "
            "duration, and sleep stage breakdown."
        )
    )
    async def get_sleep(
        ctx: Context,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return the latest sleep record with performance and stage durations."""
        try:
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                sleep = await client.get_latest_sleep()
            score = sleep.get("score", {})
            stage = score.get("stage_summary", {})
            return "\n".join(
                [
                    "status: ok",
                    "tool: get_sleep",
                    f"sleep_id: {sleep.get('id', 'n/a')}",
                    f"cycle_id: {sleep.get('cycle_id', 'n/a')}",
                    f"score_state: {sleep.get('score_state', 'UNKNOWN')}",
                    f"sleep_performance_percentage: {score.get('sleep_performance_percentage', 'n/a')}",
                    f"sleep_efficiency_percentage: {score.get('sleep_efficiency_percentage', 'n/a')}",
                    f"sleep_consistency_percentage: {score.get('sleep_consistency_percentage', 'n/a')}",
                    f"total_in_bed: {format_milli_to_hours(stage.get('total_in_bed_time_milli'))}",
                    f"total_awake: {format_milli_to_hours(stage.get('total_awake_time_milli'))}",
                    f"light_sleep: {format_milli_to_hours(stage.get('total_light_sleep_time_milli'))}",
                    f"slow_wave_sleep: {format_milli_to_hours(stage.get('total_slow_wave_sleep_time_milli'))}",
                    f"rem_sleep: {format_milli_to_hours(stage.get('total_rem_sleep_time_milli'))}",
                    f"disturbance_count: {stage.get('disturbance_count', 'n/a')}",
                    f"start: {sleep.get('start', 'n/a')}",
                    f"end: {sleep.get('end', 'n/a')}",
                ]
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)

    @mcp.tool(
        description=(
            "Get sleep need components including baseline need, sleep debt, and "
            "strain-based need from the latest sleep record."
        )
    )
    async def get_sleep_need(
        ctx: Context,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return the latest sleep need breakdown from Whoop sleep scoring."""
        try:
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                sleep = await client.get_latest_sleep()
            sleep_need = sleep.get("score", {}).get("sleep_needed", {})

            baseline = sleep_need.get("baseline_milli")
            debt = sleep_need.get("need_from_sleep_debt_milli")
            strain = sleep_need.get("need_from_recent_strain_milli")
            nap = sleep_need.get("need_from_recent_nap_milli")

            numeric_parts = [part for part in [baseline, debt, strain, nap] if part is not None]
            total_milli = sum(numeric_parts) if numeric_parts else None

            return "\n".join(
                [
                    "status: ok",
                    "tool: get_sleep_need",
                    f"sleep_id: {sleep.get('id', 'n/a')}",
                    f"cycle_id: {sleep.get('cycle_id', 'n/a')}",
                    f"score_state: {sleep.get('score_state', 'UNKNOWN')}",
                    f"baseline_need: {format_milli_to_hours(baseline)}",
                    f"sleep_debt_need: {format_milli_to_hours(debt)}",
                    f"strain_need: {format_milli_to_hours(strain)}",
                    f"nap_adjustment: {format_milli_to_hours(nap)}",
                    f"total_sleep_need: {format_milli_to_hours(total_milli)}",
                    f"sleep_window_start: {sleep.get('start', 'n/a')}",
                    f"sleep_window_end: {sleep.get('end', 'n/a')}",
                ]
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)
