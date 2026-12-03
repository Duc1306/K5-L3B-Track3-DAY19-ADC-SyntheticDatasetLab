"""Gọi model qua AWS Bedrock (Converse API).

Credential: nếu có file .env (đường dẫn ở biến LAB19_ENV_FILE, mặc định ./.env) thì nạp vào biến môi trường;
không có thì boto3 dùng credential mặc định của máy (aws configure, AWS_BEARER_TOKEN_BEDROCK, ...).
Không in hay ghi giá trị credential ra ngoài.
"""
import os
import time
from pathlib import Path

# Lỗi không nên thử lại: model không tồn tại / hết hạn, không có quyền, request sai.
NO_RETRY = {"ResourceNotFoundException", "AccessDeniedException", "ValidationException",
            "UnrecognizedClientException"}


def load_env(path=None):
    p = Path(path or os.environ.get("LAB19_ENV_FILE", ".env"))
    if not p.is_file():
        return False
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return True


def make_caller(model_id, temperature=0.8, max_tokens=2000):
    """Trả về hàm call(prompt) -> {"text", "stop_reason", "error"}.
    Gọi lỗi thì text=None và error=<tên lỗi>, để lượt đó KHÔNG bị chấm như model trả lời sai."""
    import boto3
    from botocore.config import Config
    load_env()
    client = boto3.client("bedrock-runtime", config=Config(retries={"max_attempts": 8, "mode": "adaptive"},
                                                           read_timeout=60))

    def call(prompt):
        for attempt in range(4):
            try:
                r = client.converse(modelId=model_id,
                                    messages=[{"role": "user", "content": [{"text": prompt}]}],
                                    inferenceConfig={"temperature": temperature, "maxTokens": max_tokens})
                return {"text": r["output"]["message"]["content"][0]["text"],
                        "stop_reason": r.get("stopReason"), "error": None}
            except Exception as e:
                code = getattr(e, "response", {}).get("Error", {}).get("Code") or type(e).__name__
                if code in NO_RETRY or attempt == 3:
                    return {"text": None, "stop_reason": None, "error": code}
                time.sleep(2 ** attempt)
    return call
