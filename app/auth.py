import strawberry
from fastapi import Request, Response, Depends
from .security import verify_password, create_tokens, verify_access_token, USERS
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# ───── GRAPHQL ─────
@strawberry.input
class LoginInput:
    username: str
    password: str

@strawberry.type
class AuthPayload:
    access_token: str

@strawberry.type
class UserType:
    username: str
    premium: bool

@strawberry.type
class Query:
    @strawberry.field
    def me(self, info: strawberry.Info) -> UserType:
        token = info.context["request"].headers.get("authorization", "").removeprefix("Bearer ").strip()
        payload = verify_access_token(token)
        if not payload:
            raise Exception("Invalid token")
        user = USERS[payload["sub"]]
        return UserType(username=user["username"], premium=user["premium"])

@strawberry.type
class Mutation:
    @limiter.limit("5/minute")
    @strawberry.mutation
    async def login(self, info: strawberry.Info, input: LoginInput) -> AuthPayload:
        user = USERS.get(input.username)
        if not user or not verify_password(input.password, user["hashed"]):
            raise Exception("Wrong credentials")

        access, refresh = create_tokens(input.username, user["premium"])

        response: Response = info.context["response"]
        response.set_cookie(
            key="refresh_token",
            value=refresh,
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=30*24*60*60
        )
        return AuthPayload(access_token=access)

    @strawberry.mutation
    async def refresh(self, info: strawberry.Info) -> str:
        from py_paseto import parse
        request: Request = info.context["request"]
        refresh = request.cookies.get("refresh_token")
        if not refresh:
            raise Exception("No refresh token")
        payload = parse(key=os.getenv("REFRESH_SECRET", "refresh-secret-change-me"), token=refresh)
        user = USERS[payload["sub"]]
        new_access, _ = create_tokens(user["username"], user["premium"])
        return new_access

# ───── gRPC ─────
import grpc
from concurrent import futures
from proto import auth_pb2, auth_pb2_grpc
from .security import verify_access_token

class AuthServicer(auth_pb2_grpc.AuthServiceServicer):
    def Login(self, request, context):
        user = USERS.get(request.username)
        if not user or not verify_password(request.password, user["hashed"]):
            context.abort(grpc.StatusCode.UNAUTHENTICATED, "Bad credentials")
        access, _ = create_tokens(request.username, user["premium"])
        return auth_pb2.LoginResponse(access_token=access)

    def Me(self, request, context):
        payload = verify_access_token(request.access_token)
        if not payload:
            context.abort(grpc.StatusCode.UNAUTHENTICATED, "Invalid token")
        user = USERS[payload["sub"]]
        return auth_pb2.User(username=user["username"], premium=user["premium"])

    def Refresh(self, request, context):
        from py_paseto import parse
        payload = parse(key=os.getenv("REFRESH_SECRET", "refresh-secret-change-me"), token=request.refresh_token)
        user = USERS[payload["sub"]]
        access, _ = create_tokens(user["username"], user["premium"])
        return auth_pb2.LoginResponse(access_token=access)

def serve_grpc():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    auth_pb2_grpc.add_AuthServiceServicer_to_server(AuthServicer(), server)
    server.add_insecure_port("0.0.0.0:50051")
    server.start()
    server.wait_for_termination()
