from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError

AVATAR_SIZE = 512
AVATAR_MIN_SOURCE_SIZE = 64
AVATAR_MAX_SOURCE_BYTES = 5 * 1024 * 1024
AVATAR_ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
AVATAR_ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
AVATAR_WEBP_QUALITY = 88

# Картинка 5 МБ может развернуться в сотни мегапикселей: ограничиваем
# распаковку, иначе Pillow сам поднимет DecompressionBombError.
Image.MAX_IMAGE_PIXELS = 30_000_000


class InvalidAvatarError(ValueError):
    """Файл не является поддерживаемым изображением."""


class AvatarTooSmallError(InvalidAvatarError):
    """Исходник меньше 64×64 — после кропа получится мыло."""


def normalize_avatar(data: bytes) -> bytes:
    """Проверить содержимое файла и вернуть квадратный WebP 512×512.

    Проверка по magic bytes через Pillow, а не по Content-Type: браузеру
    верить нельзя, а расширение легко подделать.
    """
    try:
        with Image.open(BytesIO(data)) as probe:
            probe.verify()

        with Image.open(BytesIO(data)) as source:
            if source.format not in AVATAR_ALLOWED_FORMATS:
                raise InvalidAvatarError("Поддерживаются JPG, PNG и WebP")

            image = ImageOps.exif_transpose(source)
            if min(image.size) < AVATAR_MIN_SOURCE_SIZE:
                raise AvatarTooSmallError(
                    f"Фото слишком маленькое — минимум {AVATAR_MIN_SOURCE_SIZE}×"
                    f"{AVATAR_MIN_SOURCE_SIZE}"
                )

            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGB")

            square = ImageOps.fit(
                image,
                (AVATAR_SIZE, AVATAR_SIZE),
                method=Image.Resampling.LANCZOS,
            )

            output = BytesIO()
            square.save(
                output,
                format="WEBP",
                quality=AVATAR_WEBP_QUALITY,
                method=6,
            )
            return output.getvalue()
    except InvalidAvatarError:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise InvalidAvatarError("Файл повреждён или не является изображением") from exc

