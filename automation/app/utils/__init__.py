
from automation.app.data_engine.read_config import ReadConfig

RC = ReadConfig()

print(RC.get_config('PATH_FILE', 'file_name'))
print(RC.get_config('PATH_FILE', 'file_name')[-4:])