import os
from rest_framework import serializers


def validate_profile_picture(image):
    allowed = [".jpg", ".jpeg", ".png", ".webp"]
    extension = os.path.splitext(image.name)[1].lower()
    if extension not in allowed:
        raise serializers.ValidationError("unsupported image type.")

    if image.size > 2 * 1024 * 1024:
        raise serializers.ValidationError("Image must not exceed 2 MB.")

    return image