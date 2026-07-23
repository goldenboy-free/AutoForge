# Import all models here so Alembic can detect them during autogenerate
from app.models.base import Base  # noqa: F401
from app.models.workspace import Workspace  # noqa: F401
from app.models.project import Project  # noqa: F401
from app.models.lead import Lead  # noqa: F401
from app.models.contact import Contact  # noqa: F401
from app.models.icp import ICP  # noqa: F401
from app.models.icp import ICPHistory  # noqa: F401
