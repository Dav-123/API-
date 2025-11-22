# Secure Auth Beast – GraphQL + gRPC in One FastAPI App

Live Demo* https://api-demo.onrender.com/graphql  
(username: `admin` / password: `password123`)

One single deployed URL gives you:

- `/graphql` → full interactive GraphQL Playground (better than Swagger)  
- gRPC server running in the background (same auth logic)  
- Proper modern auth: PASETO tokens + Argon2id + httpOnly refresh cookies  
- Rate-limited login, ready for production

Perfect for blog posts, tweets, portfolio, or actual microservices that need both GraphQL for the frontend and gRPC for fast internal calls.

## Features

- Same token verification code used by both GraphQL and gRPC  
- PASETO v4.local (way safer than JWT – no alg-none, no RS256 confusion)  
- Argon2id password hashing (2025 standard)  
- 15-minute access tokens + 30-day httpOnly refresh cookie  
- Rate limiting on login  
- Zero-downtime deploys on Render free tier

## Quick Deploy to Render (3 minutes)

1. Fork or clone this repo  
2. Go to https://dashboard.render.com → New → Web Service  
3. Connect your repo  
4. Use these exact settings:


5. Deploy → done.

Your app will be live at `https://your-name.onrender.com/graphql`

## Local Development

```bash
git clone https://github.com/yourname/secure-auth-beast.git
cd secure-auth-beast

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Compile protobuf (only needed once or when proto changes)
python -m grpc_tools.protoc -I proto --python_out=generated --grpc_python_out=generated proto/auth.proto

uvicorn main:app --reload
