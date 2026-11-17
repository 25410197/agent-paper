# Build context = thư mục webapp/ (xem docker-compose.yml) để có cả model/ lẫn backend/
FROM python:3.11-slim

WORKDIR /app

# opencv-python (dep của pytorch-grad-cam) cần các thư viện X11/GL hệ thống này để import được,
# image slim không có sẵn -> thiếu sẽ lỗi "ImportError: libxcb.so.1: cannot open shared object file".
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 libxcb1 libxext6 libxrender1 libsm6 \
    && rm -rf /var/lib/apt/lists/*

# Cài torch CPU trước (nhẹ hơn bản CUDA), rồi cài deps còn lại
COPY model/requirements.txt /app/model/requirements.txt
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r /app/backend/requirements.txt

# Copy source
COPY model /app/model
COPY backend /app/backend

WORKDIR /app/backend
EXPOSE 8000
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
