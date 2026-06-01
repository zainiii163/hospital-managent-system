from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.utils import timezone
from apps.authentication.permissions import (
    IsAdminOrLabStaff,
    IsAdminOrLabStaffOrDoctorOrPatient,
    ReadOnlyForPatient,
)
from apps.authentication.queryset_filters import filter_lab_requests_queryset
from .models import LabTest, LabRequest, LabRequestItem, LabResult
from .serializers import (
    LabTestSerializer,
    LabRequestSerializer,
    LabRequestItemSerializer,
    LabResultSerializer
)


class LabTestListCreateView(generics.ListCreateAPIView):
    """List and create lab tests."""
    queryset = LabTest.objects.all()
    serializer_class = LabTestSerializer
    permission_classes = [IsAuthenticated, IsAdminOrLabStaff]
    filterset_fields = ['category', 'is_active']
    search_fields = ['name', 'code']
    ordering_fields = ['name', 'price']


class LabTestDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a lab test."""
    queryset = LabTest.objects.all()
    serializer_class = LabTestSerializer
    permission_classes = [IsAuthenticated, IsAdminOrLabStaff]


class LabRequestListCreateView(generics.ListCreateAPIView):
    """List and create lab requests."""
    queryset = LabRequest.objects.select_related('patient', 'doctor').prefetch_related('items').all()
    serializer_class = LabRequestSerializer
    permission_classes = [IsAuthenticated, IsAdminOrLabStaffOrDoctorOrPatient, ReadOnlyForPatient]
    filterset_fields = ['status', 'priority', 'patient', 'doctor']
    search_fields = ['request_id', 'clinical_notes']
    ordering_fields = ['requested_at', 'priority']


    def get_queryset(self):
        return filter_lab_requests_queryset(self.request.user, super().get_queryset())


class LabRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a lab request."""
    queryset = LabRequest.objects.select_related('patient', 'doctor').prefetch_related('items').all()
    serializer_class = LabRequestSerializer
    permission_classes = [IsAuthenticated, IsAdminOrLabStaffOrDoctorOrPatient, ReadOnlyForPatient]

    def get_queryset(self):
        return filter_lab_requests_queryset(self.request.user, super().get_queryset())


class LabResultCreateView(generics.CreateAPIView):
    """Create lab results."""
    serializer_class = LabResultSerializer
    permission_classes = [IsAuthenticated, IsAdminOrLabStaff]


class LabResultUpdateView(generics.RetrieveUpdateAPIView):
    """Update lab results."""
    queryset = LabResult.objects.all()
    serializer_class = LabResultSerializer
    permission_classes = [IsAuthenticated, IsAdminOrLabStaff]


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrLabStaff])
def collect_sample(request, request_id):
    """Mark sample as collected for a lab request."""
    try:
        lab_request = LabRequest.objects.get(request_id=request_id)
        lab_request.status = 'sample_collected'
        lab_request.sample_collected_at = timezone.now()
        lab_request.save()
        
        return Response({
            'message': 'Sample collected successfully',
            'lab_request': LabRequestSerializer(lab_request).data
        })
    except LabRequest.DoesNotExist:
        return Response(
            {'error': 'Lab request not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrLabStaff])
def verify_result(request, result_id):
    """Verify a lab result."""
    try:
        result = LabResult.objects.get(id=result_id)
        result.verified_by = request.user
        result.verified_at = timezone.now()
        result.save()
        
        # Update lab request status if all results are verified
        lab_request = result.lab_request_item.lab_request
        all_verified = all(
            item.result.verified_by is not None
            for item in lab_request.items.all()
            if hasattr(item, 'result')
        )
        
        if all_verified:
            lab_request.status = 'completed'
            lab_request.completed_at = timezone.now()
            lab_request.save()
        
        return Response({
            'message': 'Result verified successfully',
            'result': LabResultSerializer(result).data
        })
    except LabResult.DoesNotExist:
        return Response(
            {'error': 'Lab result not found'},
            status=status.HTTP_404_NOT_FOUND
        )
