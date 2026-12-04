from alembic import op
import sqlalchemy as sa
from app.db.session import Base

# revision identifiers, used by Alembic.
revision = 'initial'
down_revision = None
branch_labels = None
depends_on = None


target_metadata = Base.metadata