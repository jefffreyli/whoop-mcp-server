from __future__ import annotations

from datetime import datetime, timedelta, timezone

from mcp.server.fastmcp import Context, FastMCP

from config import Settings

from .common import HANDLED_WHOOP_ERRORS, build_client_for_request, build_error_message


def register_historical_tools(mcp: FastMCP, settings: Settings) -> None:
    @mcp.tool(
        description=(
            "Query historical cycles for previous days to support week-over-week "
            "comparisons. You can use a day range or explicit UTC date boundaries."
        )
    )
    async def get_historical_cycles(
        ctx: Context,
        days: int = 7,
        limit: int = 14,
        start_date: str | None = None,
        end_date: str | None = None,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return historical cycle records in a configurable date window."""
        try:
            max_limit = max(1, min(limit, 60))

            start_dt: datetime | None = None
            end_dt: datetime | None = None

            if start_date:
                start_dt = datetime.fromisoformat(start_date).replace(
                    tzinfo=timezone.utc
                )
            if end_date:
                end_dt = datetime.fromisoformat(end_date).replace(tzinfo=timezone.utc)

            if not start_dt and not end_dt:
                safe_days = max(1, min(days, 60))
                end_dt = datetime.now(tz=timezone.utc)
                start_dt = end_dt - timedelta(days=safe_days)

            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                cycles = await client.get_cycles(
                    limit=max_limit,
                    start=start_dt,
                    end=end_dt,
                )

            lines = [
                "status: ok",
                "tool: get_historical_cycles",
                f"query_limit: {max_limit}",
                f"query_start: {start_dt.isoformat() if start_dt else 'n/a'}",
                f"query_end: {end_dt.isoformat() if end_dt else 'n/a'}",
                f"records_count: {len(cycles)}",
            ]

            for index, cycle in enumerate(cycles, start=1):
                score = cycle.get("score", {})
                lines.extend(
                    [
                        f"cycle_{index}_id: {cycle.get('id', 'n/a')}",
                        f"cycle_{index}_score_state: {cycle.get('score_state', 'UNKNOWN')}",
                        f"cycle_{index}_strain: {score.get('strain', 'n/a')}",
                        f"cycle_{index}_average_heart_rate_bpm: {score.get('average_heart_rate', 'n/a')}",
                        f"cycle_{index}_max_heart_rate_bpm: {score.get('max_heart_rate', 'n/a')}",
                        f"cycle_{index}_kilojoule: {score.get('kilojoule', 'n/a')}",
                        f"cycle_{index}_start: {cycle.get('start', 'n/a')}",
                        f"cycle_{index}_end: {cycle.get('end', 'n/a')}",
                    ]
                )

            return "\n".join(lines)
        except ValueError as error:
            return build_error_message(
                ValueError(
                    f"Invalid date format. Use YYYY-MM-DD for start_date/end_date. ({error})"
                )
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)
