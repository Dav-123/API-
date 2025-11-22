#!/bin/bash
set -e

echo "Compiling protobuf..."
python -m grpc_tools.protoc -I proto --python_out=generated --grpc_python_out=generated proto/auth.proto

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Build complete
