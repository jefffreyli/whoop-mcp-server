from __future__ import annotations

from mcp.server.fastmcp import Context, FastMCP

from config import Settings

from .common import (
    HANDLED_WHOOP_ERRORS,
    build_client_for_request,
    build_error_message,
    format_milli_to_minutes,
)


def register_workout_tools(mcp: FastMCP, settings: Settings) -> None:
    @mcp.tool(
        description=(
            "Get recent workout history with activity metadata and per-workout "
            "strain scores."
        )
    )
    async def get_workout_history(
        ctx: Context,
        limit: int = 10,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return recent workouts and their individual strain values."""
        try:
            history_limit = max(1, min(limit, 25))
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                workouts = await client.get_workouts(limit=history_limit)

            lines = [
                "status: ok",
                "tool: get_workout_history",
                f"limit: {history_limit}",
                f"records_count: {len(workouts)}",
            ]

            for index, workout in enumerate(workouts, start=1):
                score = workout.get("score", {})
                lines.extend(
                    [
                        f"workout_{index}_id: {workout.get('id', 'n/a')}",
                        f"workout_{index}_sport_id: {workout.get('sport_id', 'n/a')}",
                        f"workout_{index}_strain: {score.get('strain', 'n/a')}",
                        f"workout_{index}_average_heart_rate_bpm: {score.get('average_heart_rate', 'n/a')}",
                        f"workout_{index}_max_heart_rate_bpm: {score.get('max_heart_rate', 'n/a')}",
                        f"workout_{index}_kilojoule: {score.get('kilojoule', 'n/a')}",
                        f"workout_{index}_start: {workout.get('start', 'n/a')}",
                        f"workout_{index}_end: {workout.get('end', 'n/a')}",
                    ]
                )

            return "\n".join(lines)
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)

    @mcp.tool(
        description=(
            "Get time spent in heart-rate zones 1-5 for a specific workout id."
        )
    )
    async def get_hr_zones(
        ctx: Context,
        workout_id: str,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return heart-rate zone duration breakdown for one workout."""
        try:
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                workout = await client.get_workout(workout_id)
            score = workout.get("score", {})

            return "\n".join(
                [
                    "status: ok",
                    "tool: get_hr_zones",
                    f"workout_id: {workout.get('id', workout_id)}",
                    f"sport_id: {workout.get('sport_id', 'n/a')}",
                    f"score_state: {workout.get('score_state', 'UNKNOWN')}",
                    f"zone_1: {format_milli_to_minutes(score.get('zone_one_milli'))}",
                    f"zone_2: {format_milli_to_minutes(score.get('zone_two_milli'))}",
                    f"zone_3: {format_milli_to_minutes(score.get('zone_three_milli'))}",
                    f"zone_4: {format_milli_to_minutes(score.get('zone_four_milli'))}",
                    f"zone_5: {format_milli_to_minutes(score.get('zone_five_milli'))}",
                    f"total_strain: {score.get('strain', 'n/a')}",
                    f"start: {workout.get('start', 'n/a')}",
                    f"end: {workout.get('end', 'n/a')}",
                ]
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)
