"""
Auto-generated middleware file
Contains middleware functions and groups defined in the collection
"""

import os
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, List, Dict, Any
import jwt
from clerk_backend_api import Clerk
from clerk_backend_api.security.types import AuthenticateRequestOptions
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from textwrap import dedent


# Middleware: CORS Middleware
# Slug: cors_middleware
async def cors_middleware(request: Request) -> Dict[str, Any]:
    """
    CORS Middleware
    Generated from middleware ID: mid_3d9334dffe1e4b4f9b4d78449c5d5e6e
    """
    try:

        def setup_cors_middleware(app: FastAPI):
            """
            Setup CORS middleware with configuration from environment variables
            """

            # Get CORS configuration from environment variables
            origins = os.getenv("CORS_ORIGIN", "*").split(",")
            methods = os.getenv("CORS_METHOD", "GET,POST,PUT,DELETE,OPTIONS").split(",")
            allowed_headers = os.getenv("CORS_HEADERS", "*").split(",")
            exposed_headers = (
                os.getenv("CORS_EXPOSED_HEADERS", "").split(",")
                if os.getenv("CORS_EXPOSED_HEADERS")
                else []
            )
            credentials = os.getenv("CORS_CREDENTIALS", "false").lower() == "true"
            max_age = int(os.getenv("CORS_MAX_AGE", "3600"))

            # Add CORS middleware
            app.add_middleware(
                CORSMiddleware,
                allow_origins=origins,
                allow_credentials=credentials,
                allow_methods=methods,
                allow_headers=allowed_headers,
                expose_headers=exposed_headers,
                max_age=max_age,
            )

            return app

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: Request ID Middleware
# Slug: request_id_middleware
async def request_id_middleware(request: Request) -> Dict[str, Any]:
    """
    Request ID Middleware
    Generated from middleware ID: mid_03921c4912664160be009148366b628b
    """
    try:
        from fastapi import FastAPI, Request, Response
        import os
        import uuid
        import json
        from typing import Optional, Dict, Any

        def setup_request_id_middleware(app: FastAPI) -> FastAPI:
            """
            Setup Request ID middleware with configurable ID type and custom profile
            """

            # Get configuration from environment variables
            id_type = os.getenv("REQUEST_ID_TYPE", "uuid").lower()
            custom_profile_json = os.getenv("REQUEST_ID_CUSTOM_PROFILE", "")
            header_name = os.getenv("REQUEST_ID_HEADER_NAME", "X-Request-ID")

            # Parse custom profile if provided
            custom_profile: Optional[Dict[str, Any]] = None
            if custom_profile_json:
                try:
                    custom_profile = json.loads(custom_profile_json)
                except json.JSONDecodeError:
                    custom_profile = None

            # Validate ID type
            valid_id_types = ["uuid", "x-request-id", "custom"]
            if id_type not in valid_id_types:
                id_type = "uuid"

            def generate_request_id(request: Request) -> str:
                """
                Generate or extract request ID based on configured ID type
                """
                if id_type == "x-request-id":
                    # Use existing X-Request-ID header if present, otherwise generate UUID
                    existing_id = request.headers.get(
                        "X-Request-ID"
                    ) or request.headers.get("x-request-id")
                    if existing_id:
                        return existing_id
                    return str(uuid.uuid4())

                elif id_type == "custom" and custom_profile:
                    # Use custom profile to generate ID
                    # Custom profile can specify:
                    # - prefix: string prefix for the ID
                    # - suffix: string suffix for the ID
                    # - format: "uuid" or "hex" or "numeric"
                    # - length: length for hex/numeric formats

                    prefix = custom_profile.get("prefix", "")
                    suffix = custom_profile.get("suffix", "")
                    format_type = custom_profile.get("format", "uuid").lower()
                    length = int(custom_profile.get("length", 16))

                    if format_type == "uuid":
                        generated_id = str(uuid.uuid4())
                    elif format_type == "hex":
                        generated_id = uuid.uuid4().hex[:length]
                    elif format_type == "numeric":
                        # Generate numeric ID from UUID
                        generated_id = str(uuid.uuid4().int)[:length]
                    else:
                        generated_id = str(uuid.uuid4())

                    # Combine prefix, generated ID, and suffix
                    return f"{prefix}{generated_id}{suffix}"

                else:
                    # Default: generate UUID
                    return str(uuid.uuid4())

            @app.middleware("http")
            async def request_id_middleware(request: Request, call_next):
                # Generate or extract request ID
                request_id = generate_request_id(request)

                # Store request ID in request state for use in other middleware/handlers
                request.state.request_id = request_id

                # Process request
                response = await call_next(request)

                # Add request ID to response headers
                response.headers[header_name] = request_id

                return response

            return app

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: Rate Limiter Middleware
# Slug: rate_limiter_middleware
async def rate_limiter_middleware(request: Request) -> Dict[str, Any]:
    """
    Rate Limiter Middleware
    Generated from middleware ID: mid_5e2188d8868b45a6b34b17285c8f4bcf
    """
    try:
        from fastapi import FastAPI, Request, Response, HTTPException
        import os
        import time
        import asyncio
        from typing import Dict, Tuple
        from collections import defaultdict

        def setup_rate_limiter_middleware(app: FastAPI) -> FastAPI:
            """
            Setup Rate Limiter middleware with configurable capacity, refill rate, and exempted paths
            Uses token bucket algorithm for rate limiting
            Per-API rate limiting: Each API endpoint has its own rate limit per client
            """

            # Get configuration from environment variables
            capacity = int(
                os.getenv("RATE_LIMITER_CAPACITY", "2000")
            )  # Maximum requests per minute per API
            refill_rate = int(
                os.getenv("RATE_LIMITER_REFILL_RATE", "600")
            )  # Tokens added per minute per API
            exempted_path = os.getenv("RATE_LIMITER_EXEMPTED_PATH", "")

            # Validate configuration
            if capacity <= 0:
                capacity = 2000
            if refill_rate <= 0:
                refill_rate = 600
            if refill_rate > capacity:
                refill_rate = capacity  # Refill rate cannot exceed capacity

            # Token bucket storage: {(client_id, method, api_path): (tokens, last_refill_time)}
            # Key includes HTTP method to separate GET, POST, etc.
            token_buckets: Dict[Tuple[str, str, str], Tuple[float, float]] = (
                defaultdict(lambda: (float(capacity), time.time()))
            )

            # Lock for thread-safe access to token buckets
            bucket_lock = asyncio.Lock()

            def get_client_id(request: Request) -> str:
                """
                Get client identifier (IP address) for rate limiting
                """
                # Try to get real IP from various headers (for proxied requests)
                forwarded_for = request.headers.get("X-Forwarded-For")
                if forwarded_for:
                    # X-Forwarded-For can contain multiple IPs, take the first one
                    client_ip = forwarded_for.split(",")[0].strip()
                else:
                    real_ip = request.headers.get("X-Real-IP")
                    if real_ip:
                        client_ip = real_ip
                    else:
                        client_ip = request.client.host if request.client else "unknown"

                return client_ip

            def is_path_exempted(path: str, exempted_path: str) -> bool:
                """
                Check if the request path is exempted from rate limiting
                """
                if not exempted_path:
                    return False

                # Exact match or prefix match
                return path == exempted_path or path.startswith(
                    exempted_path.rstrip("/") + "/"
                )

            def refill_tokens(bucket_key: Tuple[str, str, str]) -> Tuple[float, float]:
                """
                Refill tokens for a client+API combination based on elapsed time
                Returns (current_tokens, last_refill_time)
                Note: This should be called within the bucket_lock context
                """
                current_time = time.time()
                tokens, last_refill = token_buckets[bucket_key]

                # Calculate time elapsed since last refill (in minutes)
                elapsed_minutes = (current_time - last_refill) / 60.0

                # Calculate tokens to add
                tokens_to_add = elapsed_minutes * refill_rate

                # Refill tokens (but don't exceed capacity)
                new_tokens = min(capacity, tokens + tokens_to_add)

                # Update last refill time
                new_last_refill = current_time

                # Update bucket
                token_buckets[bucket_key] = (new_tokens, new_last_refill)

                return (new_tokens, new_last_refill)

            async def consume_token(bucket_key: Tuple[str, str, str]) -> bool:
                """
                Try to consume a token from the client+API bucket
                Returns True if token was consumed, False if rate limit exceeded
                """
                async with bucket_lock:
                    tokens, last_refill = refill_tokens(bucket_key)

                    if tokens >= 1.0:
                        # Consume one token
                        token_buckets[bucket_key] = (tokens - 1.0, last_refill)
                        return True
                    else:
                        # Rate limit exceeded
                        return False

            @app.middleware("http")
            async def rate_limiter_middleware(request: Request, call_next):
                # Get request path and method
                path = request.url.path
                method = request.method

                # Check if path is exempted
                if is_path_exempted(path, exempted_path):
                    # Process request without rate limiting
                    response = await call_next(request)
                    return response

                # Get client identifier
                client_id = get_client_id(request)

                # Create bucket key combining client_id, HTTP method, and API path
                bucket_key = (client_id, method, path)

                # Try to consume a token
                allowed = await consume_token(bucket_key)

                if not allowed:
                    # Rate limit exceeded for this specific API endpoint
                    api_identifier = f"{method} {path}"
                    raise HTTPException(
                        status_code=429,
                        detail=f"Rate limit exceeded for {api_identifier}. Too many requests.",
                        headers={
                            "Retry-After": "60",
                            "X-RateLimit-Limit": str(capacity),
                            "X-RateLimit-Remaining": "0",
                            "X-RateLimit-Scope": api_identifier,
                        },
                    )

                # Process request
                response = await call_next(request)

                # Add rate limit headers to response (specific to this API+method)
                async with bucket_lock:
                    tokens, _ = refill_tokens(bucket_key)
                    remaining = max(0, int(tokens))
                    api_identifier = f"{method} {path}"
                    response.headers["X-RateLimit-Limit"] = str(capacity)
                    response.headers["X-RateLimit-Remaining"] = str(remaining)
                    response.headers["X-RateLimit-Scope"] = api_identifier

                return response

            return app

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: Auth Package Middleware
# Slug: auth_package_middleware
async def auth_package_middleware(request: Request) -> Dict[str, Any]:
    """
    Auth Package Middleware
    Generated from middleware ID: mid_a122fb26a675421abbd8faea16b89589
    """
    try:
        # Authorization:Bearer  = request.headers.get('Authorization')

        import logging
        import os
        import jwt
        from fastapi import HTTPException
        from sqlalchemy import text
        from database import SessionLocal

        # Configure logging
        logger = logging.getLogger(__name__)

        # Define public paths that don't require authentication
        public_paths = [
            "/mayson/auth/2fa/email/login",
            "/mayson/auth/2fa/email/register",
            "/mayson/auth/2fa/email/verify",
            "/mayson/auth/otp/email/login",
            "/mayson/auth/otp/email/verify",
            "/mayson/auth/user/login",
            "/mayson/auth/user/register",
            "/mayson/sso/auth/callback/",
            "/mayson/sso/auth/login/github",
            "/mayson/sso/auth/login/google",
            "/mayson/sso/auth/me",
            "/docs",
            "/openapi.json",
            "/redoc",
            "/metrics",
            "/health",
            "/healthz",
            "/favicon.ico",
        ]

        # Get the request path
        request_path = request.url.path

        # Check if any public path is in the request path
        if any(public_path in request_path for public_path in public_paths):
            logger.debug(f"Skipping authentication for public path: {request_path}")
            return {}

        # Get configuration from environment variables
        auth_package_secret_key = """asdfghjkl;jhgfytretdyfghjkmfghjgjfhg"""
        auth_package_encryption = os.getenv("AUTH_P_ENCRYPTION", "HS256")
        auth_package_existing_db = (
            os.getenv("AUTH_P_EXISTING_DB", "true").lower() == "true"
        )
        auth_package_table_name = "mayson_platform_auth_otp"
        auth_package_identity_key = os.getenv("AUTH_P_IDENTITY_KEY", "email")

        # Extract JWT token from Authorization header
        auth_header = request.headers.get("Authorization") or request.headers.get(
            "authorization"
        )

        if not auth_header:
            logger.warning(f"No Authorization header found for {request.url.path}")
            raise HTTPException(status_code=401, detail="Authorization header missing")

        # Extract token from "Bearer <token>" format
        token = None
        if auth_header.startswith("Bearer ") or auth_header.startswith("bearer "):
            token = auth_header[7:]
        else:
            token = auth_header

        try:
            # Decode and verify JWT token
            decoded_token = jwt.decode(
                token, auth_package_secret_key, algorithms=[auth_package_encryption]
            )

            logger.debug(
                f"JWT decoded successfully. Token contains: {list(decoded_token.keys())}"
            )

            # Extract user data from the 'data' field (as per your login service structure)
            if "data" not in decoded_token:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid token structure: 'data' field not found",
                )

            user_data = decoded_token["data"]

            # Validate against database if enabled
            if auth_package_existing_db:
                if auth_package_identity_key not in user_data:
                    raise HTTPException(
                        status_code=401,
                        detail=f"Invalid token: required field '{auth_package_identity_key}' not found in token data",
                    )

                token_value = user_data[auth_package_identity_key]

                # Validate user exists in database
                db = SessionLocal()
                try:
                    query = text(
                        f"SELECT COUNT(*) FROM {auth_package_table_name} WHERE {auth_package_identity_key} = :value"
                    )
                    result = db.execute(query, {"value": token_value})
                    count = result.scalar()

                    if count == 0:
                        logger.warning(f"User {token_value} not found in database")
                        raise HTTPException(
                            status_code=401,
                            detail="Invalid token: user not found or inactive",
                        )

                    logger.debug(f"User {token_value} validated successfully")
                except Exception as e:
                    logger.error(f"Database validation error: {str(e)}")
                    raise HTTPException(
                        status_code=500,
                        detail=f"Error validating token against database: {str(e)}",
                    )
                finally:
                    db.close()

            # Store decoded token in request state for use in route handlers
            request.state.auth_package_middleware = {
                "table_data": {
                    "table_name": auth_package_table_name,
                    "identity_key": auth_package_identity_key,
                }
            }
            request.state.decoded_token = decoded_token
            request.state.token_user_data = user_data
            request.state.token_user = user_data.get(auth_package_identity_key)

            logger.debug(
                f"Token validated successfully for user: {user_data.get(auth_package_identity_key)}"
            )

            return {"user_data": user_data, "decoded_token": decoded_token}

        except jwt.ExpiredSignatureError:
            logger.warning(f"JWT token has expired for {request.url.path}")
            raise HTTPException(status_code=401, detail="Token has expired")
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid JWT token for {request.url.path}: {str(e)}")
            raise HTTPException(status_code=401, detail="Invalid token")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Internal server error during authentication: {str(e)}",
            )

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: Request Logger Middleware
# Slug: request_logger_middleware
async def request_logger_middleware(request: Request) -> Dict[str, Any]:
    """
    Request Logger Middleware
    Generated from middleware ID: mid_faa4b1e6cdf6463eb8759b1948df3346
    """
    try:
        import os
        import time
        import logging
        import json
        from fastapi import FastAPI, Request, Response
        from typing import Dict, Any

        # Configure logging
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)

        def setup_request_logger_middleware(app: FastAPI) -> FastAPI:
            """
            Setup Request Logger middleware with configurable logging fields
            """

            # Get configuration from environment variables
            log_method = os.getenv("REQUEST_LOG_METHOD", "true").lower() == "true"
            log_status = os.getenv("REQUEST_LOG_STATUS", "true").lower() == "true"
            log_headers = os.getenv("REQUEST_LOG_HEADERS", "false").lower() == "true"
            log_body = os.getenv("REQUEST_LOG_BODY", "false").lower() == "true"
            log_url = os.getenv("REQUEST_LOG_URL", "true").lower() == "true"
            log_response_time = (
                os.getenv("REQUEST_LOG_RESPONSE_TIME", "true").lower() == "true"
            )
            log_query_params = (
                os.getenv("REQUEST_LOG_QUERY_PARAMS", "false").lower() == "true"
            )
            log_level = os.getenv("REQUEST_LOG_LEVEL", "INFO").upper()

            # Set log level
            numeric_level = getattr(logging, log_level, logging.INFO)
            logger.setLevel(numeric_level)

            @app.middleware("http")
            async def request_logger_middleware(request: Request, call_next):
                # Record start time
                start_time = time.time()

                # Extract request information
                method = request.method
                url = str(request.url)
                path = request.url.path
                query_params = dict(request.query_params)
                headers = dict(request.headers)

                # Get request body if needed
                body = None
                if log_body and request.method in ["POST", "PUT", "PATCH"]:
                    try:
                        body_bytes = await request.body()
                        if body_bytes:
                            body = body_bytes.decode("utf-8")
                            # Try to parse as JSON for better formatting
                            try:
                                body = json.loads(body)
                            except json.JSONDecodeError:
                                pass  # Keep as string if not valid JSON
                    except Exception:
                        body = "[Unable to read body]"

                # Process request
                response = await call_next(request)

                # Calculate response time
                process_time = time.time() - start_time
                response_time_ms = round(process_time * 1000, 3)

                # Build log message components
                log_parts = []

                if log_method:
                    log_parts.append(method)

                if log_url:
                    log_parts.append(path)

                if log_status:
                    log_parts.append(str(response.status_code))

                if log_response_time:
                    log_parts.append(f"{response_time_ms} ms")

                # Add additional info if enabled
                additional_info = []

                if log_query_params and query_params:
                    additional_info.append(f"query={query_params}")

                if log_headers and headers:
                    # Filter sensitive headers
                    filtered_headers = {
                        k: v
                        for k, v in headers.items()
                        if k.lower() not in ["authorization", "cookie", "x-api-key"]
                    }
                    if filtered_headers:
                        additional_info.append(f"headers={filtered_headers}")

                if log_body and body is not None:
                    # Truncate large bodies
                    body_str = str(body)
                    if len(body_str) > 500:
                        body_str = body_str[:500] + "... [truncated]"
                    additional_info.append(f"body={body_str}")

                # Combine all parts
                log_message = " ".join(log_parts)
                if additional_info:
                    log_message += " - " + " | ".join(additional_info)

                # Log the request
                if response.status_code >= 500:
                    logger.error(log_message)
                elif response.status_code >= 400:
                    logger.warning(log_message)
                else:
                    logger.info(log_message)

                # Add response time header
                response.headers["X-Process-Time"] = str(response_time_ms)

                return response

            return app

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware Group Dependency Functions


async def platform_auth_platform_auth_middleware_group_dependency(
    request: Request,
) -> Dict[str, Any]:
    """
    Dependency function for middleware group: platform_auth_platform_auth_middleware_group
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute auth_package_middleware
    middleware_result = await auth_package_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result


async def default_dependency(request: Request) -> Dict[str, Any]:
    """
    Dependency function for middleware group: default
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute request_id_middleware
    middleware_result = await request_id_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    # Execute cors_middleware
    middleware_result = await cors_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    # Execute rate_limiter_middleware
    middleware_result = await rate_limiter_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    # Execute request_logger_middleware
    middleware_result = await request_logger_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result
