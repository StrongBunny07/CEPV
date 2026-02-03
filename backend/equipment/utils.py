import pandas as pd
import io
from django.core.files.uploadedfile import InMemoryUploadedFile
from .models import Dataset, Equipment


def parse_csv_file(file):
    """
    Parse CSV file and return pandas DataFrame
    """
    try:
        if isinstance(file, InMemoryUploadedFile):
            content = file.read().decode('utf-8')
            file.seek(0)  # Reset file pointer
            df = pd.read_csv(io.StringIO(content))
        else:
            df = pd.read_csv(file)
        
        # Validate required columns
        required_columns = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")
        
        return df
    
    except Exception as e:
        raise ValueError(f"Error parsing CSV file: {str(e)}")


def calculate_statistics(df):
    """
    Calculate summary statistics from DataFrame
    """
    stats = {
        'total_count': len(df),
        'avg_flowrate': float(df['Flowrate'].mean()),
        'avg_pressure': float(df['Pressure'].mean()),
        'avg_temperature': float(df['Temperature'].mean()),
        'equipment_types': df['Type'].value_counts().to_dict()
    }
    return stats


def save_dataset_to_db(df, filename, user):
    """
    Save parsed DataFrame to database
    """
    # Calculate statistics
    stats = calculate_statistics(df)
    
    # Create Dataset record
    dataset = Dataset.objects.create(
        name=filename,
        uploaded_by=user,
        file_path=filename,
        total_count=stats['total_count'],
        avg_flowrate=stats['avg_flowrate'],
        avg_pressure=stats['avg_pressure'],
        avg_temperature=stats['avg_temperature'],
        equipment_types=stats['equipment_types']
    )
    
    # Create Equipment records
    equipment_list = []
    for _, row in df.iterrows():
        equipment_list.append(
            Equipment(
                dataset=dataset,
                name=row['Equipment Name'],
                type=row['Type'],
                flowrate=float(row['Flowrate']),
                pressure=float(row['Pressure']),
                temperature=float(row['Temperature'])
            )
        )
    
    Equipment.objects.bulk_create(equipment_list)
    
    # Maintain only last 5 datasets per user
    maintain_dataset_limit(user)
    
    return dataset


def maintain_dataset_limit(user, limit=5):
    """
    Keep only the last N datasets per user
    """
    user_datasets = Dataset.objects.filter(uploaded_by=user).order_by('-uploaded_at')
    total_datasets = user_datasets.count()
    if total_datasets > limit:
        datasets_to_delete = user_datasets[limit:]
        for dataset in datasets_to_delete:
            dataset.delete()


def get_chart_data(dataset):
    """
    Prepare data for charts
    """
    equipment_list = list(dataset.equipment.all().values(
        'name', 'type', 'flowrate', 'pressure', 'temperature'
    ))
    
    chart_data = {
        'equipment_names': [eq['name'] for eq in equipment_list],
        'flowrates': [eq['flowrate'] for eq in equipment_list],
        'pressures': [eq['pressure'] for eq in equipment_list],
        'temperatures': [eq['temperature'] for eq in equipment_list],
        'type_distribution': dataset.equipment_types
    }
    
    return chart_data
