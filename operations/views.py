from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q
from .models import FinancialOperation
from .serializers import FinancialOperationSerializer


class FinancialOperationViewSet(viewsets.ModelViewSet):
    """
    API端点，允许查看和编辑财务操作
    支持标准的CRUD操作和自定义搜索
    """
    queryset = FinancialOperation.objects.all()
    serializer_class = FinancialOperationSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['operation_type', 'category', 'operation_date']
    search_fields = ['description', 'category','operation_type']
    ordering_fields = ['amount', 'operation_date', 'created_at']
    ordering = ['-operation_date']  # 默认排序

    def get_queryset(self):
        """
        重写get_queryset以支持更复杂的过滤
        """
        queryset = FinancialOperation.objects.all()

        # 按金额范围过滤
        min_amount = self.request.query_params.get('min_amount')
        max_amount = self.request.query_params.get('max_amount')

        if min_amount:
            queryset = queryset.filter(amount__gte=min_amount)
        if max_amount:
            queryset = queryset.filter(amount__lte=max_amount)

        # 按日期范围过滤
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        if start_date:
            queryset = queryset.filter(operation_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(operation_date__lte=end_date)

        return queryset

    @action(detail=False, methods=['get'])
    def search(self, request):
        """
        自定义搜索端点 - 支持多字段搜索和过滤
        """
        queryset = self.get_queryset()

        # 获取查询参数
        operation_type = request.query_params.get('type')
        category = request.query_params.get('category')
        min_amount = request.query_params.get('min_amount')
        max_amount = request.query_params.get('max_amount')
        description = request.query_params.get('description')

        # 应用过滤器
        if operation_type:
            queryset = queryset.filter(operation_type=operation_type)
        if category:
            queryset = queryset.filter(category__icontains=category)
        if min_amount:
            queryset = queryset.filter(amount__gte=float(min_amount))
        if max_amount:
            queryset = queryset.filter(amount__lte=float(max_amount))
        if description:
            queryset = queryset.filter(description__icontains=description)

        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        获取统计信息
        """
        from django.db.models import Sum, Count, Avg

        queryset = self.get_queryset()

        stats = {
            'total_operations': queryset.count(),
            'total_income': queryset.filter(operation_type='income').aggregate(Sum('amount'))['amount__sum'] or 0,
            'total_expense': queryset.filter(operation_type='expense').aggregate(Sum('amount'))['amount__sum'] or 0,
            'average_amount': queryset.aggregate(Avg('amount'))['amount__avg'] or 0,
        }

        return Response(stats)