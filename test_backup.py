import pytest
import os
import shutil
import tempfile
from backup import get_current_state, create_backup, backup_base, source_dirs

@pytest.fixture
def temp_dir():
    """Создаёт временную папку с тестовыми файлами"""
    old_source = source_dirs.copy()
    test_dir = tempfile.mkdtemp()
    
    # Создаём тестовые файлы
    for i in range(3):
        with open(os.path.join(test_dir, f"file{i}.txt"), "w") as f:
            f.write(f"Test content {i}")
    
    # Временно подменяем source_dirs
    source_dirs.clear()
    source_dirs.append(test_dir)
    
    yield test_dir
    
    # Возвращаем как было
    source_dirs.clear()
    source_dirs.extend(old_source)
    shutil.rmtree(test_dir)

def test_get_current_state(temp_dir):
    """Проверяет, что get_current_state видит все файлы"""
    state = get_current_state()
    
    assert len(state) == 3
    for i in range(3):
        assert any(f"file{i}.txt" in path for path in state.keys())

def test_create_backup(temp_dir):
    """Проверяет создание бэкапа"""
    old_backup_base = backup_base
    test_backup_dir = tempfile.mkdtemp()
    globals()['backup_base'] = test_backup_dir
    
    backup_path = create_backup()
    
    # Проверяем, что бэкап создался
    assert os.path.exists(backup_path)
    assert len(os.listdir(backup_path)) >= 1
    
    # Очистка
    globals()['backup_base'] = old_backup_base
    shutil.rmtree(test_backup_dir)

def test_rotation(temp_dir):
    """Проверяет ротацию бэкапов"""
    import backup
    import time
    old_backup_base = backup.backup_base
    
    test_backup_dir = tempfile.mkdtemp()
    backup.backup_base = test_backup_dir
    
    # Устанавливаем лимит 5
    if hasattr(backup, 'backup_manager'):
        backup.backup_manager.max_backups = 5
    
    # Создаём 6 бэкапов с задержкой 1 секунда
    for _ in range(6):
        backup.create_backup()
        time.sleep(1)  # Чтобы имена бэкапов не совпадали
    
    # Проверяем, что осталось 5
    backups = [d for d in os.listdir(test_backup_dir) if d.startswith("backup_")]
    assert len(backups) == 5
    
    # Возвращаем как было
    backup.backup_base = old_backup_base
    shutil.rmtree(test_backup_dir)
