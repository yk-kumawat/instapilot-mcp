
from instapilot.instagram.client.client import InstagramClient


class AnalyticsClient(InstagramClient):
    """Handle Instagram account and media analytics."""

    def get_account_insights(self) -> list[dict]:
        """Retrieve account-level Instagram insights."""

        result = self._request(
            method="GET",
            endpoint=f"/{self.instagram_user_id}/insights",
            params={
                "metric": (
                    "reach,views,accounts_engaged,total_interactions"
                ),
                "period": "day",
                "metric_type": "total_value"
            }
        )

        return result.get("data", [])

    def get_media_insights(self, media_id: str) -> list[dict]:
        """Retrieve insights for an individual post or Reel."""

        if not isinstance(media_id, str):
            raise ValueError("Media ID must be a string.")

        if not media_id.strip():
            raise ValueError("Media ID cannot be empty.")

        media_id = media_id.strip()

        result = self._request(
            method="GET",
            endpoint=f"/{media_id}/insights",
            params={
                "metric": "reach,views,total_interactions"
            }
        )

        return result.get("data", [])

    def compare_media_performance(
        self,
        media_ids: list[str]
    ) -> dict:
        """Compare performance metrics across multiple posts."""

        if not isinstance(media_ids, list):
            raise ValueError("Media IDs must be provided as a list.")
        
        if not 2 <= len(media_ids) <= 5:
            raise ValueError(
                "Provide between 2 and 5 media IDs."
            )
        
        if any(
            not isinstance(media_id, str) or not media_id.strip()
            for media_id in media_ids
        ):
            raise ValueError(
                "Each media ID must be a non-empty string."
            )
        
        media_ids = [media_id.strip() for media_id in media_ids]
        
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
                if isinstance(
                    post["metrics"].get(metric_name),
                    (int, float)
                )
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
