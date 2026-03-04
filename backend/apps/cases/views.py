"""Case API views."""

from django.contrib.postgres.search import SearchQuery
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.cases.filters import CaseFilter
from apps.cases.models import Case
from apps.cases.serializers import (
    CaseAssignSerializer,
    CaseCreateSerializer,
    CaseSerializer,
    CaseTransitionSerializer,
)
from apps.cases.services import CaseService
from apps.users.models import User


class CaseViewSet(viewsets.ModelViewSet):
    """Case CRUD + transition operations."""

    permission_classes = [IsAuthenticated]
    filterset_class = CaseFilter
    search_fields = ['case_id', 'subject_name', 'subject_email', 'subject_phone']

    def get_queryset(self):
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return Case.objects.none()

        queryset = Case.objects.filter(
            company_id=self.request.company_id,
            is_deleted=False,
        ).select_related(
            'company',
            'verification_type',
            'requesting_organization',
            'assigned_to',
            'team',
            'claimed_by',
        )

        search_term = self.request.query_params.get('search')
        if search_term:
            queryset = queryset.filter(search_vector=SearchQuery(search_term))

        return queryset.order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'create':
            return CaseCreateSerializer
        if self.action == 'assign':
            return CaseAssignSerializer
        if self.action == 'transition':
            return CaseTransitionSerializer
        return CaseSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        case = CaseService.create(serializer.validated_data, request.user.company, actor=request.user)
        out = CaseSerializer(case, context=self.get_serializer_context())
        return Response(out.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        case = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        assignee = get_object_or_404(
            User,
            id=serializer.validated_data['assignee_id'],
            company_id=request.company_id,
            is_active=True,
        )
        case = CaseService.assign(case=case, assignee=assignee, actor=request.user)
        return Response(CaseSerializer(case).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def transition(self, request, pk=None):
        case = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            case = CaseService.transition(
                case=case,
                new_status=serializer.validated_data['status'],
                actor=request.user,
            )
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(CaseSerializer(case).data, status=status.HTTP_200_OK)
