from rest_framework import serializers
from .models import Chat


class NewChatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chat
        fields = ["id", "created_at", "messages", "title"]
        read_only_fields = ["id", "created_at"]


class MessagesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chat
        fields = ["id", "created_at", "messages"]
        read_only_fields = ["id", "created_at"]

    def update(self, instance, validated_data):
        # Append new messages to existing messages list
        new_messages = validated_data.get('messages', [])
        if isinstance(new_messages, list):
            instance.messages.extend(new_messages)
        else:
            instance.messages = new_messages
        instance.save()
        return instance


class ChatHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Chat
        fields = ["id", "created_at", "messages", "title"]
        read_only_fields = ["id", "created_at"]

    def to_representation(self, instance):
        # Get the default representation
        data = super().to_representation(instance)

        # Sort messages by timestamp if they have one, otherwise keep original order
        messages = data.get('messages', [])
        if messages and isinstance(messages, list) and len(messages) > 0:
            # Check if messages have timestamp field
            if isinstance(messages[0], dict) and 'timestamp' in messages[0]:
                data['messages'] = sorted(
                    messages, key=lambda x: x.get('timestamp', ''))
            # If no timestamp, messages are already in order (appended sequentially)

        return data


class ChatListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chat
        fields = ["id", "created_at", "title"]
        read_only_fields = ["id", "created_at"]
