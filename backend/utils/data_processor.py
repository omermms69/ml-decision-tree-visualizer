"""CSV veri isleme ve dogrulama"""
import pandas as pd
import os


def load_csv(file_path):
    """CSV dosyasini yukle"""
    if not os.path.exists(file_path):
        raise ValueError(f"File not found: {file_path}")
    try:
        # Try UTF-8 first, then Latin-1 for Turkish characters
        try:
            data = pd.read_csv(file_path, encoding='utf-8')
        except UnicodeDecodeError:
            data = pd.read_csv(file_path, encoding='latin-1')

        # Clean column names - remove BOM and whitespace
        data.columns = data.columns.str.replace('\ufeff', '').str.strip()

        return data
    except Exception as e:
        raise ValueError(f"CSV read error: {str(e)}")


def validate_data(data, target_attribute):
    """Veri setini dogrula"""
    errors = []
    warnings = []

    if data.empty:
        errors.append("Dataset is empty")

    if target_attribute not in data.columns:
        errors.append(f"Target attribute '{target_attribute}' not found")

    missing_counts = data.isnull().sum()
    if missing_counts.any():
        missing_cols = missing_counts[missing_counts > 0].to_dict()
        warnings.append(f"Missing values found: {missing_cols}")

    if len(data) < 5:
        warnings.append("Very few samples (< 5). More data recommended.")

    if target_attribute in data.columns:
        n_classes = data[target_attribute].nunique()
        if n_classes < 2:
            errors.append("Target must have at least 2 classes")
        elif n_classes > 20:
            warnings.append(f"Too many classes ({n_classes}). May take long.")

    if errors:
        raise ValueError("Validation errors: " + "; ".join(errors))

    return {
        'valid': True,
        'warnings': warnings,
        'row_count': len(data),
        'column_count': len(data.columns),
        'columns': list(data.columns)
    }


def get_data_info(data):
    """Veri seti hakkinda bilgi al"""
    columns_list = list(data.columns)
    info = {
        'rows': len(data),
        'columns': columns_list,
        'column_names': columns_list,
        'column_types': {},
        'missing_values': {},
        'unique_values': {},
        'sample_rows': data.head(5).to_dict(orient='records')
    }

    for col in data.columns:
        info['column_types'][col] = str(data[col].dtype)
        info['missing_values'][col] = int(data[col].isnull().sum())
        info['unique_values'][col] = int(data[col].nunique())

    return info


def preprocess_data(data):
    """Veri on isleme"""
    data = data.dropna()
    for col in data.columns:
        if data[col].dtype == 'object':
            data[col] = data[col].str.strip()
    return data


def detect_and_remove_id_columns(data, target_attribute):
    """
    ID benzeri sutunlari otomatik algilayip cikarir.
    Bir sutun ID'dir eger:
    - Tum degerleri benzersiz ise (unique count == row count)
    - Ve numerik ise
    - Ve target attribute degilse
    """
    columns_to_keep = []
    id_columns = []

    for col in data.columns:
        # Target attribute'u her zaman tut
        if col == target_attribute:
            columns_to_keep.append(col)
            continue

        # Benzersiz deger sayisi satir sayisina esitse ve numerik ise ID olabilir
        unique_ratio = data[col].nunique() / len(data)
        is_numeric = pd.api.types.is_numeric_dtype(data[col])

        # %90'dan fazla benzersiz deger varsa ve numerik ise ID kabul et
        if unique_ratio >= 0.9 and is_numeric:
            id_columns.append(col)
        else:
            columns_to_keep.append(col)

    # ID sutunlari varsa uyar ve cikar
    if id_columns:
        print(f"INFO: ID-like columns detected and removed: {id_columns}")
        data = data[columns_to_keep]

    return data, id_columns
