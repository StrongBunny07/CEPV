from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.http import HttpResponse
from .models import Dataset, Equipment
from .serializers import DatasetSerializer, DatasetSummarySerializer, EquipmentSerializer, UserSerializer
from .utils import parse_csv_file, save_dataset_to_db, get_chart_data
from .pdf_generator import generate_pdf_report


class DatasetViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Dataset operations
    """
    queryset = Dataset.objects.all()
    serializer_class = DatasetSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filter datasets to show only the user's own datasets
        """
        return Dataset.objects.filter(uploaded_by=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'list':
            return DatasetSummarySerializer
        return DatasetSerializer
    
    @action(detail=False, methods=['post'])
    def upload(self, request):
        """
        Upload CSV file and create dataset
        """
        try:
            if 'file' not in request.FILES:
                return Response(
                    {'error': 'No file provided'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            file = request.FILES['file']
            
            # Validate file type
            if not file.name.endswith('.csv'):
                return Response(
                    {'error': 'Only CSV files are allowed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Parse CSV
            df = parse_csv_file(file)
            
            # Save to database
            dataset = save_dataset_to_db(df, file.name, request.user)
            
            # Return dataset with full details
            serializer = DatasetSerializer(dataset)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'error': f'An error occurred: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        """
        Get summary statistics for a dataset
        """
        dataset = self.get_object()
        summary = {
            'id': dataset.id,
            'name': dataset.name,
            'uploaded_at': dataset.uploaded_at,
            'total_count': dataset.total_count,
            'statistics': {
                'avg_flowrate': dataset.avg_flowrate,
                'avg_pressure': dataset.avg_pressure,
                'avg_temperature': dataset.avg_temperature
            },
            'equipment_types': dataset.equipment_types
        }
        return Response(summary)
    
    @action(detail=True, methods=['get'])
    def chart_data(self, request, pk=None):
        """
        Get data formatted for charts
        """
        dataset = self.get_object()
        data = get_chart_data(dataset)
        return Response(data)
    
    @action(detail=True, methods=['get'])
    def download_pdf(self, request, pk=None):
        """
        Generate and download PDF report
        """
        try:
            dataset = self.get_object()
            pdf = generate_pdf_report(dataset)
            
            response = HttpResponse(pdf, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{dataset.name}_report.pdf"'
            return response
        
        except Exception as e:
            return Response(
                {'error': f'Error generating PDF: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """
        Get last 5 uploaded datasets for the current user
        """
        datasets = Dataset.objects.filter(uploaded_by=request.user)[:5]
        serializer = DatasetSummarySerializer(datasets, many=True)
        return Response(serializer.data)


class EquipmentViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Equipment operations (read-only)
    """
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = Equipment.objects.all()
        dataset_id = self.request.query_params.get('dataset', None)
        if dataset_id:
            queryset = queryset.filter(dataset_id=dataset_id)
        return queryset


@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    """
    Register a new user
    """
    try:
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email', '')
        
        if not username or not password:
            return Response(
                {'error': 'Username and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if User.objects.filter(username=username).exists():
            return Response(
                {'error': 'Username already exists'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email
        )
        
        token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            'user': UserSerializer(user).data,
            'token': token.key
        }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    """
    Login user and return token
    """
    try:
        username = request.data.get('username')
        password = request.data.get('password')
        
        user = authenticate(username=username, password=password)
        
        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key
            })
        else:
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
    
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_user(request):
    """
    Logout user by deleting token
    """
    try:
        request.user.auth_token.delete()
        return Response({'message': 'Successfully logged out'})
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
