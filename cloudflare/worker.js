function jsonResponse(data, status = 200) {
  return Response.json(data, { status });
}

async function parseJsonBody(request, maxBytes = 1024 * 1024) {
  const contentLength = request.headers.get("Content-Length");

  if (contentLength !== null) {
    const declaredLength = Number(contentLength);

    if (!Number.isSafeInteger(declaredLength) || declaredLength < 0) {
      return {
        success: false,
        status: 400,
        error: "Invalid Content-Length header.",
      };
    }

    if (declaredLength > maxBytes) {
      return {
        success: false,
        status: 413,
        error: "Request body is too large. Maximum allowed size is 1 MB.",
      };
    }
  }

  if (!request.body) {
    return {
      success: false,
      status: 400,
      error: "Request body contains invalid JSON.",
    };
  }

  const reader = request.body.getReader();
  const chunks = [];
  let totalBytes = 0;

  try {
    while (true) {
      const { done, value } = await reader.read();

      if (done) break;

      totalBytes += value.byteLength;

      if (totalBytes > maxBytes) {
        await reader.cancel().catch(() => {});

        return {
          success: false,
          status: 413,
          error: "Request body is too large. Maximum allowed size is 1 MB.",
        };
      }

      chunks.push(value);
    }
  } catch {
    return {
      success: false,
      status: 400,
      error: "Unable to read request body.",
    };
  } finally {
    reader.releaseLock();
  }

  try {
    const combined = new Uint8Array(totalBytes);
    let offset = 0;

    for (const chunk of chunks) {
      combined.set(chunk, offset);
      offset += chunk.byteLength;
    }

    const body = JSON.parse(new TextDecoder().decode(combined));

    if (body === null || typeof body !== "object" || Array.isArray(body)) {
      return {
        success: false,
        status: 400,
        error: "Request body must be a valid JSON object.",
      };
    }

    return {
      success: true,
      data: body,
    };
  } catch {
    return {
      success: false,
      status: 400,
      error: "Request body contains invalid JSON.",
    };
  }
}

async function createInstagramMediaContainer(post, env) {
  const apiVersion = env.META_GRAPH_API_VERSION;
  const instagramUserId = env.INSTAGRAM_USER_ID;
  const accessToken = env.INSTAGRAM_ACCESS_TOKEN;

  if (!apiVersion || !instagramUserId || !accessToken) {
    throw new Error("Instagram API configuration is incomplete.");
  }

  const endpoint = `https://graph.facebook.com/${apiVersion}/${instagramUserId}/media`;

  const params = new URLSearchParams();

  params.set("caption", post.caption || "");
  params.set("access_token", accessToken);

  if (post.media_type === "IMAGE") {
    params.set("image_url", post.media_url);
  } else if (post.media_type === "REEL") {
    params.set("media_type", "REELS");
    params.set("video_url", post.media_url);
    params.set("share_to_feed", String(Boolean(post.share_to_feed)));
  } else {
    throw new Error(`Unsupported media type: ${post.media_type}`);
  }

  const response = await fetch(endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: params.toString(),
  });

  const result = await response.json();

  if (!response.ok || result.error) {
    throw new Error(
      result.error?.message ||
        `Instagram API request failed with status ${response.status}.`,
    );
  }

  if (!result.id) {
    throw new Error("Instagram API did not return a container ID.");
  }

  return result.id;
}

async function getInstagramContainerStatus(creationId, env) {
  const apiVersion = env.META_GRAPH_API_VERSION;
  const accessToken = env.INSTAGRAM_ACCESS_TOKEN;

  const endpoint = `https://graph.facebook.com/${apiVersion}/${creationId}`;

  const params = new URLSearchParams({
    fields: "status_code,status",
    access_token: accessToken,
  });

  const response = await fetch(`${endpoint}?${params.toString()}`);

  const result = await response.json();

  if (!response.ok || result.error) {
    throw new Error(
      result.error?.message ||
        `Instagram status request failed with status ${response.status}.`,
    );
  }

  if (!result.status_code) {
    throw new Error("Instagram API did not return a container status.");
  }

  return {
    status_code: result.status_code,
    status: result.status || "",
  };
}

async function publishInstagramMedia(creationId, env) {
  const apiVersion = env.META_GRAPH_API_VERSION;
  const instagramUserId = env.INSTAGRAM_USER_ID;
  const accessToken = env.INSTAGRAM_ACCESS_TOKEN;

  if (!creationId || !instagramUserId || !accessToken) {
    throw new Error("Instagram publishing configuration is incomplete.");
  }

  const endpoint = `https://graph.facebook.com/${apiVersion}/${instagramUserId}/media_publish`;

  const params = new URLSearchParams({
    creation_id: creationId,
    access_token: accessToken,
  });

  const response = await fetch(endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: params.toString(),
  });

  const result = await response.json();

  if (!response.ok || result.error) {
    throw new Error(
      result.error?.message ||
        `Instagram publishing failed with status ${response.status}.`,
    );
  }

  if (!result.id) {
    throw new Error("Instagram API did not return a published media ID.");
  }

  return result.id;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname === "/" && request.method === "GET") {
      return jsonResponse({
        application: "InstaPilot",
        service: "Cloudflare Worker API",
        status: "running",
      });
    }

    if (url.pathname.startsWith("/api/")) {
      const authHeader = request.headers.get("Authorization");
      const expectedToken = env.WORKER_API_SECRET;

      if (!expectedToken) {
        return jsonResponse(
          {
            success: false,
            error: "Server authentication is not configured",
          },
          500,
        );
      }

      const suppliedToken = authHeader?.match(/^Bearer\s+(.+)$/i)?.[1];

      let isAuthenticated = false;

      if (suppliedToken) {
        const encoder = new TextEncoder();

        const suppliedHash = await crypto.subtle.digest(
          "SHA-256",
          encoder.encode(suppliedToken),
        );

        const expectedHash = await crypto.subtle.digest(
          "SHA-256",
          encoder.encode(expectedToken),
        );

        const suppliedBytes = new Uint8Array(suppliedHash);
        const expectedBytes = new Uint8Array(expectedHash);

        let difference = 0;

        for (let i = 0; i < suppliedBytes.length; i++) {
          difference |= suppliedBytes[i] ^ expectedBytes[i];
        }

        isAuthenticated = difference === 0;
      }

      if (!isAuthenticated) {
        return jsonResponse(
          {
            success: false,
            error: "Unauthorized: Invalid or missing API token",
          },
          401,
        );
      }
    }

    const { success } = await env.API_RATE_LIMITER.limit({
      key: "instapilot-shared-api",
    });

    if (!success) {
      return jsonResponse(
        {
          success: false,
          error: "Too many requests. Please try again later.",
        },
        429,
      );
    }

    if (url.pathname === "/api/scheduled-posts" && request.method === "GET") {
      try {
        const { results } = await env.DB.prepare(
          `SELECT *
                     FROM scheduled_posts
                     ORDER BY scheduled_at ASC
                     LIMIT 100`,
        ).all();

        return jsonResponse({
          success: true,
          count: results.length,
          posts: results,
        });
      } catch (error) {
        console.error("Scheduling API error:", error);

        return jsonResponse(
          {
            success: false,
            error: "An internal server error occurred.",
          },
          500,
        );
      }
    }

    if (url.pathname === "/api/scheduled-posts" && request.method === "POST") {
      try {
        const parsedBody = await parseJsonBody(request);

        if (!parsedBody.success) {
          return jsonResponse(
            {
              success: false,
              error: parsedBody.error,
            },
            parsedBody.status,
          );
        }

        const body = parsedBody.data;

        const {
          media_type,
          media_url,
          caption = "",
          scheduled_at,
          share_to_feed = true,
        } = body;

        if (!["IMAGE", "REEL"].includes(media_type)) {
          return jsonResponse(
            {
              success: false,
              error: "media_type must be IMAGE or REEL",
            },
            400,
          );
        }

        if (typeof media_url !== "string" || !media_url.trim()) {
          return jsonResponse(
            {
              success: false,
              error: "A valid media_url is required",
            },
            400,
          );
        }

        let parsedUrl;

        try {
          parsedUrl = new URL(media_url);
        } catch {
          return jsonResponse(
            {
              success: false,
              error: "media_url must be a valid URL",
            },
            400,
          );
        }

        if (!["http:", "https:"].includes(parsedUrl.protocol)) {
          return jsonResponse(
            {
              success: false,
              error: "media_url must use HTTP or HTTPS",
            },
            400,
          );
        }

        if (typeof caption !== "string" || typeof share_to_feed !== "boolean") {
          return jsonResponse(
            {
              success: false,
              error: "Invalid caption or share_to_feed value",
            },
            400,
          );
        }

        if (
          typeof scheduled_at !== "string" ||
          !scheduled_at.trim() ||
          !Number.isFinite(Date.parse(scheduled_at))
        ) {
          return jsonResponse(
            {
              success: false,
              error: "A valid scheduled_at date is required",
            },
            400,
          );
        }

        const id = crypto.randomUUID();
        const now = new Date().toISOString();

        await env.DB.prepare(
          `INSERT INTO scheduled_posts (
                        id,
                        media_type,
                        media_url,
                        caption,
                        share_to_feed,
                        scheduled_at,
                        created_at,
                        updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
        )
          .bind(
            id,
            media_type,
            media_url.trim(),
            caption,
            share_to_feed ? 1 : 0,
            new Date(scheduled_at).toISOString(),
            now,
            now,
          )
          .run();

        return jsonResponse(
          {
            success: true,
            message: "Post scheduled successfully",
            post: {
              id,
              media_type,
              media_url: media_url.trim(),
              caption,
              share_to_feed,
              scheduled_at: new Date(scheduled_at).toISOString(),
              status: "pending",
              created_at: now,
            },
          },
          201,
        );
      } catch (error) {
        console.error("Scheduling API error:", error);

        return jsonResponse(
          {
            success: false,
            error: "An internal server error occurred.",
          },
          500,
        );
      }
    }

    if (
      request.method === "PUT" &&
      url.pathname.startsWith("/api/scheduled-posts/")
    ) {
      try {
        const id = decodeURIComponent(url.pathname.split("/").pop());

        if (!id) {
          return jsonResponse(
            {
              success: false,
              error: "Post ID is required",
            },
            400,
          );
        }

        const parsedBody = await parseJsonBody(request);

        if (!parsedBody.success) {
          return jsonResponse(
            {
              success: false,
              error: parsedBody.error,
            },
            parsedBody.status,
          );
        }

        const body = parsedBody.data;

        const existing = await env.DB.prepare(
          `SELECT *
           FROM scheduled_posts
           WHERE id = ?`,
        )
          .bind(id)
          .first();

        if (!existing) {
          return jsonResponse(
            {
              success: false,
              error: "Scheduled post not found",
            },
            404,
          );
        }

        if (existing.status !== "pending") {
          return jsonResponse(
            {
              success: false,
              error: "Only pending posts can be updated",
            },
            409,
          );
        }

        const allowedFields = [
          "media_url",
          "caption",
          "scheduled_at",
          "share_to_feed",
        ];

        const updates = [];

        for (const field of allowedFields) {
          if (Object.hasOwn(body, field)) {
            updates.push(field);
          }
        }

        if (updates.length === 0) {
          return jsonResponse(
            {
              success: false,
              error: "No valid fields provided for update",
            },
            400,
          );
        }

        if (updates.includes("media_url")) {
          if (typeof body.media_url !== "string" || !body.media_url.trim()) {
            return jsonResponse(
              {
                success: false,
                error: "media_url must be a non-empty string",
              },
              400,
            );
          }

          let parsedUrl;

          try {
            parsedUrl = new URL(body.media_url);
          } catch {
            return jsonResponse(
              {
                success: false,
                error: "Invalid media_url",
              },
              400,
            );
          }

          if (!["http:", "https:"].includes(parsedUrl.protocol)) {
            return jsonResponse(
              {
                success: false,
                error: "media_url must use HTTP or HTTPS",
              },
              400,
            );
          }
        }

        if (updates.includes("caption") && typeof body.caption !== "string") {
          return jsonResponse(
            {
              success: false,
              error: "caption must be a string",
            },
            400,
          );
        }

        if (
          updates.includes("share_to_feed") &&
          typeof body.share_to_feed !== "boolean"
        ) {
          return jsonResponse(
            {
              success: false,
              error: "share_to_feed must be a boolean",
            },
            400,
          );
        }

        if (updates.includes("scheduled_at")) {
          if (
            typeof body.scheduled_at !== "string" ||
            !body.scheduled_at.trim() ||
            !Number.isFinite(Date.parse(body.scheduled_at))
          ) {
            return jsonResponse(
              {
                success: false,
                error: "Invalid scheduled_at date",
              },
              400,
            );
          }
        }

        const values = updates.map((field) => {
          if (field === "media_url") {
            return body[field].trim();
          }

          if (field === "scheduled_at") {
            return new Date(body[field]).toISOString();
          }

          if (field === "share_to_feed") {
            return body[field] ? 1 : 0;
          }

          return body[field];
        });

        const setClause = updates.map((field) => `${field} = ?`).join(", ");

        const now = new Date().toISOString();

        await env.DB.prepare(
          `UPDATE scheduled_posts
                     SET ${setClause}, updated_at = ?
                     WHERE id = ?
                     AND status = 'pending'`,
        )
          .bind(...values, now, id)
          .run();

        const updated = await env.DB.prepare(
          `SELECT *
                     FROM scheduled_posts
                     WHERE id = ?`,
        )
          .bind(id)
          .first();

        return jsonResponse({
          success: true,
          message: "Scheduled post updated successfully",
          post: updated,
        });
      } catch (error) {
        console.error("Scheduling API error:", error);

        return jsonResponse(
          {
            success: false,
            error: "An internal server error occurred.",
          },
          500,
        );
      }
    }

    if (
      request.method === "DELETE" &&
      url.pathname.startsWith("/api/scheduled-posts/")
    ) {
      try {
        const id = decodeURIComponent(url.pathname.split("/").pop());

        if (!id) {
          return jsonResponse(
            {
              success: false,
              error: "Post ID is required",
            },
            400,
          );
        }

        const existing = await env.DB.prepare(
          `SELECT *
                     FROM scheduled_posts
                     WHERE id = ?`,
        )
          .bind(id)
          .first();

        if (!existing) {
          return jsonResponse(
            {
              success: false,
              error: "Scheduled post not found",
            },
            404,
          );
        }

        if (existing.status !== "pending") {
          return jsonResponse(
            {
              success: false,
              error: "Only pending posts can be cancelled",
            },
            409,
          );
        }

        const now = new Date().toISOString();

        await env.DB.prepare(
          `UPDATE scheduled_posts
                     SET status = 'cancelled',
                         updated_at = ?
                     WHERE id = ?
                     AND status = 'pending'`,
        )
          .bind(now, id)
          .run();

        const cancelled = await env.DB.prepare(
          `SELECT *
                     FROM scheduled_posts
                     WHERE id = ?`,
        )
          .bind(id)
          .first();

        return jsonResponse({
          success: true,
          message: "Scheduled post cancelled successfully",
          post: cancelled,
        });
      } catch (error) {
        console.error("Scheduling API error:", error);

        return jsonResponse(
          {
            success: false,
            error: "An internal server error occurred.",
          },
          500,
        );
      }
    }

    return jsonResponse(
      {
        success: false,
        error: "Endpoint not found",
      },
      404,
    );
  },

  async scheduled(controller, env, ctx) {
    const now = new Date(controller.scheduledTime).toISOString();

    const leaseCutoff = new Date(Date.parse(now) - 5 * 60 * 1000).toISOString();

    try {
      const { results } = await env.DB.prepare(
        `SELECT
            id,
            media_type,
            media_url,
            caption,
            share_to_feed,
            scheduled_at,
            status,
            retry_count,
            creation_id,
            publish_attempted_at
         FROM scheduled_posts
         WHERE (
            status = 'pending'
            AND scheduled_at <= ?
         )
         OR (
            status = 'publishing'
            AND updated_at <= ?
            AND publish_attempted_at IS NULL
         )
         ORDER BY scheduled_at ASC
         LIMIT 10`,
      )
        .bind(now, leaseCutoff)
        .all();

      console.log("InstaPilot Cron Trigger executed:", {
        scheduledTime: now,
        cron: controller.cron,
        duePostsCount: results.length,
      });

      for (const post of results) {
        let claim;

        if (post.status === "pending") {
          claim = await env.DB.prepare(
            `UPDATE scheduled_posts
               SET status = 'publishing',
                   updated_at = ?
               WHERE id = ?
               AND status = 'pending'
               AND publish_attempted_at IS NULL`,
          )
            .bind(now, post.id)
            .run();
        } else if (post.status === "publishing") {
          claim = await env.DB.prepare(
            `UPDATE scheduled_posts
               SET updated_at = ?
               WHERE id = ?
               AND status = 'publishing'
               AND updated_at <= ?
               AND publish_attempted_at IS NULL`,
          )
            .bind(now, post.id, leaseCutoff)
            .run();
        }

        if (claim?.meta?.changes === 1) {
          console.log("Post successfully claimed:", post.id);
        } else {
          console.log("Post already claimed:", post.id);
          continue;
        }

        if (!post.creation_id) {
          try {
            const creationId = await createInstagramMediaContainer(post, env);

            const saveResult = await env.DB.prepare(
              `UPDATE scheduled_posts
                 SET creation_id = ?,
                     updated_at = ?
                 WHERE id = ?
                 AND status = 'publishing'
                 AND creation_id IS NULL`,
            )
              .bind(creationId, now, post.id)
              .run();

            if (saveResult.meta.changes !== 1) {
              console.error("Container ID could not be saved to D1:", {
                postId: post.id,
                creationId,
              });

              continue;
            }

            console.log("Instagram media container created:", {
              postId: post.id,
              creationId,
            });
          } catch (error) {
            await env.DB.prepare(
              `UPDATE scheduled_posts
                 SET status = 'failed',
                     error_message = ?,
                     retry_count = retry_count + 1,
                     updated_at = ?
                 WHERE id = ?
                 AND status = 'publishing'`,
            )
              .bind(error.message, now, post.id)
              .run();

            console.error("Media container creation failed:", {
              postId: post.id,
              error: error.message,
            });
          }

          continue;
        }

        let containerStatus;

        try {
          containerStatus = await getInstagramContainerStatus(
            post.creation_id,
            env,
          );
        } catch (error) {
          console.error("Container status check failed:", {
            postId: post.id,
            error: error.message,
          });

          continue;
        }

        if (containerStatus.status_code === "IN_PROGRESS") {
          await env.DB.prepare(
            `UPDATE scheduled_posts
               SET updated_at = ?
               WHERE id = ?
               AND status = 'publishing'`,
          )
            .bind(now, post.id)
            .run();

          console.log("Instagram container is still processing:", post.id);
          continue;
        }

        if (
          containerStatus.status_code === "ERROR" ||
          containerStatus.status_code === "EXPIRED"
        ) {
          const errorMessage =
            containerStatus.status ||
            `Instagram container status: ${containerStatus.status_code}`;

          await env.DB.prepare(
            `UPDATE scheduled_posts
               SET status = 'failed',
                   error_message = ?,
                   retry_count = retry_count + 1,
                   updated_at = ?
               WHERE id = ?
               AND status = 'publishing'`,
          )
            .bind(errorMessage, now, post.id)
            .run();

          console.error("Instagram container processing failed:", {
            postId: post.id,
            status: containerStatus.status_code,
          });

          continue;
        }

        if (containerStatus.status_code === "PUBLISHED") {
          await env.DB.prepare(
            `UPDATE scheduled_posts
             SET status = 'failed',
                 error_message = ?,
                 updated_at = ?
             WHERE id = ?
             AND status = 'publishing'`,
          )
            .bind(
              "Instagram reports this container as already published. Manual reconciliation is required.",
              now,
              post.id,
            )
            .run();

          console.error(
            "Container is already published; manual review required:",
            {
              postId: post.id,
              creationId: post.creation_id,
            },
          );

          continue;
        }

        if (containerStatus.status_code !== "FINISHED") {
          console.log("Unexpected Instagram container status:", {
            postId: post.id,
            status: containerStatus.status_code,
          });

          continue;
        }

        console.log("Instagram container is ready to publish:", post.id);

        if (post.publish_attempted_at) {
          await env.DB.prepare(
            `UPDATE scheduled_posts
               SET status = 'failed',
                   error_message = ?,
                   updated_at = ?
               WHERE id = ?
               AND status = 'publishing'`,
          )
            .bind(
              "A previous publishing attempt was recorded. Manual reconciliation is required.",
              now,
              post.id,
            )
            .run();

          console.error("Previous publishing attempt detected:", {
            postId: post.id,
            publishAttemptedAt: post.publish_attempted_at,
          });

          continue;
        }

        const attemptResult = await env.DB.prepare(
          `UPDATE scheduled_posts
             SET publish_attempted_at = ?,
                 updated_at = ?
             WHERE id = ?
             AND status = 'publishing'
             AND creation_id = ?
             AND publish_attempted_at IS NULL`,
        )
          .bind(now, now, post.id, post.creation_id)
          .run();

        if (attemptResult.meta.changes !== 1) {
          console.error("Could not record publishing attempt; skipping:", {
            postId: post.id,
          });
          continue;
        }

        try {
          const publishedMediaId = await publishInstagramMedia(
            post.creation_id,
            env,
          );

          const updateResult = await env.DB.prepare(
            `UPDATE scheduled_posts
               SET status = 'published',
                   published_media_id = ?,
                   error_message = NULL,
                   updated_at = ?
               WHERE id = ?
               AND status = 'publishing'
               AND creation_id = ?`,
          )
            .bind(publishedMediaId, now, post.id, post.creation_id)
            .run();

          if (updateResult.meta.changes !== 1) {
            console.error("Published media could not be recorded in D1:", {
              postId: post.id,
              publishedMediaId,
            });
            continue;
          }

          console.log("Instagram post published successfully:", {
            postId: post.id,
            publishedMediaId,
          });
        } catch (error) {
          await env.DB.prepare(
            `UPDATE scheduled_posts
               SET status = 'failed',
                   error_message = ?,
                   updated_at = ?
               WHERE id = ?
               AND status = 'publishing'`,
          )
            .bind(
              `Publishing outcome uncertain; manual reconciliation required: ${error.message}`,
              now,
              post.id,
            )
            .run();

          console.error("Instagram publishing outcome is uncertain:", {
            postId: post.id,
            error: error.message,
          });
        }
      }
    } catch (error) {
      console.error("Cron execution failed:", error.message);
    }
  },
};
