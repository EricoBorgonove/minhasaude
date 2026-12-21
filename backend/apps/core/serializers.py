from rest_framework import serializers


class StrictSerializer(serializers.Serializer):
    """Rejeita campos não declarados (additionalProperties: false no contrato).

    Impede forjar campos do servidor como owner, role, id ou email_verified_at.
    """

    def to_internal_value(self, data):
        if isinstance(data, dict):
            unknown = set(data) - set(self.fields)
            if unknown:
                raise serializers.ValidationError(
                    {field: ["Campo não permitido."] for field in sorted(unknown)}
                )
        return super().to_internal_value(data)
