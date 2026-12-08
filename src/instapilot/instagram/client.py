
import httpx

from instapilot.config import get_settings


class InstagramAPIError(Exception):
    """Raised when the Meta Instagram API returns an error."""


class InstagramClient:
    def __init__(self):
        settings = get_settings()

        self.access_token = settings.instagram_access_token
        self.instagram_user_id = settings.instagram_user_id
        self.base_url = (
            f"https://graph.facebook.com/"
            f"{settings.meta_graph_api_version}"
        )

    def get_profile(self) -> dict:
        """Retrieve the connected Instagram professional account."""

        url = f"{self.base_url}/{self.instagram_user_id}"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "fields": "id,username,media_count"
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                print("META ERROR DETAILS:", error)
                raise InstagramAPIError(message)

            return data

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc

    
    def get_recent_media(self, limit: int = 5) -> list[dict]:
        """Retrieve recent Instagram posts and Reels."""

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        url = f"{self.base_url}/{self.instagram_user_id}/media"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "fields": (
                "id,caption,media_type,media_url,"
                "permalink,timestamp,thumbnail_url"
            ),
            "limit": limit,
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                raise InstagramAPIError(message)

            return data.get("data", [])

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc



    def get_account_insights(self) -> list[dict]:
        """Retrieve account-level Instagram insights."""

        url = f"{self.base_url}/{self.instagram_user_id}/insights"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "metric": (
                "reach,views,accounts_engaged,total_interactions"
            ),
            "period": "day",
            "metric_type": "total_value",
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                raise InstagramAPIError(message)

            return data.get("data", [])

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc



    def get_media_insights(self, media_id: str) -> list[dict]:
        """Retrieve insights for an individual Instagram post or Reel."""

        if not media_id or not media_id.strip():
            raise ValueError("Media ID cannot be empty.")

        url = f"{self.base_url}/{media_id}/insights"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "metric": "reach,views,total_interactions",
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                raise InstagramAPIError(message)

            return data.get("data", [])

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc


    
    
    def compare_media_performance(
        self, media_ids: list[str]
    ) -> dict:
        """Compare performance metrics across multiple posts."""

        if not 2 <= len(media_ids) <= 5:
            raise ValueError(
                "Provide between 2 and 5 media IDs."
            )

        if len(set(media_ids)) != len(media_ids):
            raise ValueError(
                "Duplicate media IDs are not allowed."
            )

        results = []

        for media_id in media_ids:
            insights = self.get_media_insights(media_id)

            metrics = {}

            for metric in insights:
                values = metric.get("values", [])
                value = values[0].get("value") if values else None
                metrics[metric["name"]] = value

            reach = metrics.get("reach")
            interactions = metrics.get("total_interactions")

            engagement_rate = None

            if isinstance(reach, (int, float)) and reach > 0:
                if isinstance(interactions, (int, float)):
                    engagement_rate = round(
                        (interactions / reach) * 100, 2
                    )

            results.append({
                "media_id": media_id,
                "metrics": metrics,
                "engagement_rate_by_reach_percent": engagement_rate
            })

        def best_post(metric_name):
            candidates = [
                post for post in results
                if isinstance(post["metrics"].get(metric_name), (int, float))
            ]

            if not candidates:
                return None

            best = max(
                candidates,
                key=lambda post: post["metrics"][metric_name]
            )

            return {
                "media_id": best["media_id"],
                "value": best["metrics"][metric_name]
            }

        ranked_posts = sorted(
            results,
            key=lambda post: (
                post["metrics"].get("total_interactions")
                if isinstance(
                    post["metrics"].get("total_interactions"),
                    (int, float)
                )
                else -1
            ),
            reverse=True
        )

        for rank, post in enumerate(ranked_posts, start=1):
            post["interaction_rank"] = rank

        return {
            "posts": ranked_posts,
            "summary": {
                "best_reach": best_post("reach"),
                "most_views": best_post("views"),
                "most_interactions": best_post("total_interactions")
            }
        }




    def get_media_comments(
        self, media_id: str, limit: int = 50
    ) -> list[dict]:
        """Retrieve comments on an Instagram post or Reel."""

        if not media_id or not media_id.strip():
            raise ValueError("Media ID cannot be empty.")

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        url = f"{self.base_url}/{media_id}/comments"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "fields": "id,text,username,timestamp",
            "limit": limit,
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                raise InstagramAPIError(message)

            return data.get("data", [])

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc

    
    def get_unanswered_comments(
        self, media_id: str, limit: int = 50
    ) -> list[dict]:
        """Find comments without a reply from our account."""

        if not media_id or not media_id.strip():
            raise ValueError("Media ID cannot be empty.")

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        profile = self.get_profile()
        own_username = profile.get("username", "").casefold()

        if not own_username:
            raise InstagramAPIError(
                "Could not identify the connected Instagram account."
            )

        # Retrieve original comments.
        comments = self.get_media_comments(
            media_id=media_id,
            limit=limit
        )

        unanswered = []

        for comment in comments:
            comment_id = comment.get("id")

            if not comment_id:
                continue

            # Retrieve replies for this individual comment.
            url = f"{self.base_url}/{comment_id}/replies"

            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }

            params = {
                "fields": "id,text,username,timestamp,from,parent_id",
                "limit": 100,
            }

            own_reply_found = False

            try:
                while True:
                    response = httpx.get(
                        url,
                        headers=headers,
                        params=params,
                        timeout=30.0,
                    )

                    data = response.json()

                    if response.is_error:
                        error = data.get("error", {})
                        message = error.get(
                            "message", "Unknown Meta API error"
                        )
                        raise InstagramAPIError(message)

                    replies = data.get("data", [])

                    for reply in replies:
                        author = reply.get("from") or {}

                        reply_username = (
                            author.get("username")
                            or reply.get("username")
                            or ""
                        )

                        if reply_username.casefold() == own_username:
                            own_reply_found = True
                            break

                    if own_reply_found:
                        break

                    # Continue through additional reply pages.
                    paging = data.get("paging", {})
                    after = paging.get("cursors", {}).get("after")

                    if not after or not paging.get("next"):
                        break

                    params["after"] = after

            except httpx.RequestError as exc:
                raise InstagramAPIError(
                    f"Could not connect to Meta API: {exc}"
                ) from exc

            if not own_reply_found:
                unanswered.append(comment)

        return unanswered



    def reply_to_comment(
        self,
        comment_id: str,
        message: str
    ) -> dict:
        """Publish a reply to an Instagram comment."""

        if not comment_id or not comment_id.strip():
            raise ValueError("Comment ID cannot be empty.")

        if not message or not message.strip():
            raise ValueError("Reply message cannot be empty.")

        url = f"{self.base_url}/{comment_id}/replies"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        payload = {
            "message": message.strip()
        }

        try:
            response = httpx.post(
                url,
                headers=headers,
                data=payload,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                raise InstagramAPIError(
                    error.get("message", "Failed to reply to comment.")
                )

            return {
                "success": True,
                "comment_id": comment_id,
                "reply": message.strip(),
                "response": data
            }

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc
