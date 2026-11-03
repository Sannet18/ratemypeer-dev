from rest_framework import serializers
from .models import AllowedKeyword, Review

class ReviewInputSerializer(serializers.ModelSerializer):
    reviewee_Id = serializers.IntegerField(source="reviewee_id", min_value=1, required=False)
    rating = serializers.IntegerField(min_value=1, max_value=5, required=False)
    keywords = serializers.ListField(child=serializers.CharField(allow_blank=False), required=False)
    message = serializers.CharField(allow_blank=False, trim_whitespace=True, required=False)

    class Meta:
        model = Review
        fields = ["reviewee_Id", "rating", "keywords", "message"]

    def validate(self, attrs):
        if not self.partial:
            for field in ('reviewee_id', 'rating', 'message'):
                if field not in attrs:
                    raise serializers.ValidationError({field: 'This field is required.'})
        if 'keywords' in attrs:
            supplied = attrs['keywords']
            if len(supplied) != len(set(supplied)):
                raise serializers.ValidationError({'keywords': 'Duplicate keywords are not allowed.'})
            allowed = set(AllowedKeyword.objects.filter(label__in=supplied).values_list('label', flat=True))
            if set(supplied) != allowed:
                raise serializers.ValidationError({'keywords': 'Only allowed keywords may be used.'})
        return attrs