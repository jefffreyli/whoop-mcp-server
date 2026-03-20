from __future__ import annotations

from mcp.server.fastmcp import Context, FastMCP

from config import Settings

from .common import (
    HANDLED_WHOOP_ERRORS,
    as_float,
    build_client_for_request,
    build_error_message,
    summarize_trend,
)


def register_recovery_tools(mcp: FastMCP, settings: Settings) -> None:
    @mcp.tool(
        description=(
            "Get today's Whoop recovery score and recovery metrics such as HRV and "
            "resting heart rate."
        )
    )
    async def get_recovery(
        ctx: Context,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return the latest recovery record with score and recovery biometrics."""
        try:
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                recovery = await client.get_latest_recovery()
            score = recovery.get("score", {})
            return "\n".join(
                [
                    "status: ok",
                    "tool: get_recovery",
                    f"cycle_id: {recovery.get('cycle_id', 'n/a')}",
                    f"score_state: {recovery.get('score_state', 'UNKNOWN')}",
                    f"recovery_score_percent: {score.get('recovery_score', 'n/a')}",
                    f"resting_heart_rate_bpm: {score.get('resting_heart_rate', 'n/a')}",
                    f"hrv_rmssd_milli: {score.get('hrv_rmssd_milli', 'n/a')}",
                    f"spo2_percentage: {score.get('spo2_percentage', 'n/a')}",
                    f"skin_temp_celsius: {score.get('skin_temp_celsius', 'n/a')}",
                    f"respiratory_rate: {score.get('respiratory_rate', 'n/a')}",
                    f"user_calibrating: {score.get('user_calibrating', 'n/a')}",
                    f"created_at: {recovery.get('created_at', 'n/a')}",
                    f"updated_at: {recovery.get('updated_at', 'n/a')}",
                ]
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)

    @mcp.tool(
        description=(
            "Get recent Whoop resting heart rate data sourced from the latest "
            "available recovery record."
        )
    )
    async def get_resting_heart_rate(
        ctx: Context,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return resting heart rate from the most recent recovery record."""
        try:
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                recovery = await client.get_latest_recovery()
            score = recovery.get("score", {})
            return "\n".join(
                [
                    "status: ok",
                    "tool: get_resting_heart_rate",
                    f"cycle_id: {recovery.get('cycle_id', 'n/a')}",
                    f"score_state: {recovery.get('score_state', 'UNKNOWN')}",
                    f"resting_heart_rate_bpm: {score.get('resting_heart_rate', 'n/a')}",
                    f"recovery_score_percent: {score.get('recovery_score', 'n/a')}",
                    f"measured_at: {recovery.get('created_at', 'n/a')}",
                    f"updated_at: {recovery.get('updated_at', 'n/a')}",
                ]
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)

    @mcp.tool(
        description=(
            "Get respiratory rate, SpO2, and skin temperature trends from recent "
            "recovery records."
        )
    )
    async def get_health_metrics(
        ctx: Context,
        days: int = 7,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return trending health metrics from recent recovery records."""
        try:
            lookback = max(1, min(days, 30))
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                recoveries = await client.get_recoveries(limit=lookback)

            if not recoveries:
                return "\n".join(
                    [
                        "status: ok",
                        "tool: get_health_metrics",
                        f"days_queried: {lookback}",
                        "records_count: 0",
                    ]
                )

            respiratory_values: list[float] = []
            spo2_values: list[float] = []
            skin_temp_values: list[float] = []

            for recovery in reversed(recoveries):
                score = recovery.get("score", {})
                respiratory = as_float(score.get("respiratory_rate"))
                spo2 = as_float(score.get("spo2_percentage"))
                skin_temp = as_float(score.get("skin_temp_celsius"))
                if respiratory is not None:
                    respiratory_values.append(respiratory)
                if spo2 is not None:
                    spo2_values.append(spo2)
                if skin_temp is not None:
                    skin_temp_values.append(skin_temp)

            def _avg(values: list[float]) -> str:
                if not values:
                    return "n/a"
                return f"{sum(values) / len(values):.2f}"

            latest = recoveries[0]
            latest_score = latest.get("score", {})
            return "\n".join(
                [
                    "status: ok",
                    "tool: get_health_metrics",
                    f"days_queried: {lookback}",
                    f"records_count: {len(recoveries)}",
                    f"latest_cycle_id: {latest.get('cycle_id', 'n/a')}",
                    f"latest_respiratory_rate: {latest_score.get('respiratory_rate', 'n/a')}",
                    f"latest_spo2_percentage: {latest_score.get('spo2_percentage', 'n/a')}",
                    f"latest_skin_temp_celsius: {latest_score.get('skin_temp_celsius', 'n/a')}",
                    f"avg_respiratory_rate: {_avg(respiratory_values)}",
                    f"avg_spo2_percentage: {_avg(spo2_values)}",
                    f"avg_skin_temp_celsius: {_avg(skin_temp_values)}",
                    f"respiratory_rate_trend: {summarize_trend(respiratory_values)}",
                    f"spo2_trend: {summarize_trend(spo2_values)}",
                    f"skin_temp_trend: {summarize_trend(skin_temp_values)}",
                    f"latest_created_at: {latest.get('created_at', 'n/a')}",
                ]
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)
