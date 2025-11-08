from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from django.core.cache import cache

class CachedPagination(PageNumberPagination):
    page_size = 5

    def get_paginated_response(self, data):
        key = f"page_cache_{self.request.get_full_path()}"
        cache.set(key, data, timeout=60)
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })
