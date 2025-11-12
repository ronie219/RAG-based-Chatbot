from rest_framework import serializers


class ChatRequestSerializer(serializers.Serializer):
    """Serializer for chat request."""
    message = serializers.CharField(required=True, max_length=1000)
    conversation_id = serializers.CharField(required=False, allow_blank=True)


class ChatResponseSerializer(serializers.Serializer):
    """Serializer for chat response."""
    response = serializers.CharField()
    conversation_id = serializers.CharField()
    sources = serializers.ListField(
        child=serializers.DictField(),
        required=False
    )

