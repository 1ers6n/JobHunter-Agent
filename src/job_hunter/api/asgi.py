from job_hunter.api.app import LOCAL_BIND_HOST, create_app
from job_hunter.infrastructure.local_config import default_data_dir, validate_data_dir

data_dir = validate_data_dir(default_data_dir())
data_dir.mkdir(parents=True, exist_ok=True)

app = create_app(data_dir / "jobhunter.sqlite3")
