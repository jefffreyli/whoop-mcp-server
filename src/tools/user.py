from __future__ import annotations

from mcp.server.fastmcp import Context, FastMCP

from config import Settings

from .common import HANDLED_WHOOP_ERRORS, build_client_for_request, build_error_message


def register_user_tools(mcp: FastMCP, settings: Settings) -> None:
    @mcp.tool(
        description=(
            "Get user profile and body measurements including max heart rate, weight, "
            "and height."
        )
    )
    async def get_profile(
        ctx: Context,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> str:
        """Return basic user identity and body measurement data."""
        try:
            async with build_client_for_request(
                settings,
                ctx=ctx,
                access_token=access_token,
                refresh_token=refresh_token,
            ) as client:
                profile = await client.get_profile_basic()
                body = await client.get_body_measurements()
            return "\n".join(
                [
                    "status: ok",
                    "tool: get_profile",
                    f"user_id: {profile.get('user_id', 'n/a')}",
                    f"email: {profile.get('email', 'n/a')}",
                    f"first_name: {profile.get('first_name', 'n/a')}",
                    f"last_name: {profile.get('last_name', 'n/a')}",
                    f"height_meter: {body.get('height_meter', 'n/a')}",
                    f"weight_kilogram: {body.get('weight_kilogram', 'n/a')}",
                    f"max_heart_rate: {body.get('max_heart_rate', 'n/a')}",
                ]
            )
        except HANDLED_WHOOP_ERRORS as error:
            return build_error_message(error)
