from functools import lru_cache
from json import dumps
from urllib.parse import quote
from uuid import uuid4

import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.config import settings

AVATAR_PREFIX = "avatars"
MISSING_BUCKET_CODES = {"404", "NoSuchBucket", "NotFound"}

_bucket_ready = False


class StorageError(Exception):
    """S3/RustFS недоступен или отверг операцию."""


@lru_cache
def _client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
            connect_timeout=5,
            read_timeout=15,
            retries={"max_attempts": 2, "mode": "standard"},
        ),
    )


def avatar_url(key: str | None) -> str | None:
    """Публичный URL объекта. Бакет открыт на чтение через ensure_bucket."""
    if not key:
        return None
    return (
        f"{settings.s3_public_url.rstrip('/')}/"
        f"{quote(settings.s3_bucket)}/{quote(key, safe='/')}"
    )


def ensure_bucket() -> None:
    """Создать бакет и открыть публичное чтение — один раз на процесс.

    Инициализацию делает приложение, а не отдельный контейнер: так не нужен
    образ `mc` и лишняя зависимость в compose.
    """
    global _bucket_ready
    if _bucket_ready:
        return

    client = _client()
    try:
        client.head_bucket(Bucket=settings.s3_bucket)
    except ClientError as exc:
        code = str(exc.response.get("Error", {}).get("Code", ""))
        if code not in MISSING_BUCKET_CODES:
            raise StorageError("Не удалось проверить хранилище фото") from exc
        try:
            client.create_bucket(Bucket=settings.s3_bucket)
        except (BotoCoreError, ClientError) as create_exc:
            raise StorageError("Не удалось создать хранилище фото") from create_exc

    # Аватары публичные: <img> обращается к S3 напрямую, без подписи.
    policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "PublicReadAvatars",
                "Effect": "Allow",
                "Principal": "*",
                "Action": ["s3:GetObject"],
                "Resource": [f"arn:aws:s3:::{settings.s3_bucket}/*"],
            }
        ],
    }
    try:
        client.put_bucket_policy(Bucket=settings.s3_bucket, Policy=dumps(policy))
    except (BotoCoreError, ClientError) as exc:
        raise StorageError("Не удалось открыть публичное чтение фото") from exc

    _bucket_ready = True


def upload_avatar(user_id: int, data: bytes) -> str:
    ensure_bucket()
    key = f"{AVATAR_PREFIX}/{user_id}/{uuid4().hex}.webp"
    try:
        _client().put_object(
            Bucket=settings.s3_bucket,
            Key=key,
            Body=data,
            ContentType="image/webp",
            CacheControl="public, max-age=31536000, immutable",
        )
    except (BotoCoreError, ClientError) as exc:
        raise StorageError("Не удалось сохранить фото в хранилище") from exc
    return key


def delete_avatar(key: str | None) -> None:
    if not key:
        return
    try:
        _client().delete_object(Bucket=settings.s3_bucket, Key=key)
    except (BotoCoreError, ClientError) as exc:
        # Старое фото могло быть уже удалено — это не повод ломать запрос.
        raise StorageError("Не удалось удалить старое фото") from exc
