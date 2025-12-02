"""Initialize plugins package"""

# This file makes plugins/ a Python package and auto-imports all plugins

# Import all plugins to trigger @register_plugin decorators
from . import impact_analyzer
from . import test_runner
from . import monolith_detector
from . import reverse_deps
from . import package_analyzer
from . import dependency_explainer
from . import refactoring_planner
from . import git_hotspot_analyzer
from . import code_quality_scorer
