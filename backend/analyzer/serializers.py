from rest_framework import serializers


class EmailAnalysisInputSerializer(serializers.Serializer):
    subject = serializers.CharField(required=False, allow_blank=True, default="")
    body = serializers.CharField(required=False, allow_blank=True, default="")
    has_links = serializers.BooleanField(required=False, default=False)
    has_attachments = serializers.BooleanField(required=False, default=False)

    def validate(self, attrs):
        subject = (attrs.get("subject") or "").strip()
        body = (attrs.get("body") or "").strip()
        if not subject and not body:
            raise serializers.ValidationError(
                "Debes proporcionar al menos el asunto o el cuerpo del correo para analizarlo."
            )
        attrs["subject"] = subject
        attrs["body"] = body
        return attrs
