#!/usr/bin/env python3
"""Debug Tree-sitter Java parsing to understand method structure"""

from mapper import CodeMapper
from config import MapperConfig
import json

config = MapperConfig(max_depth=2, languages=['java'])
mapper = CodeMapper(config)

# Just analyze one file we know has methods
test_file = 'C:/Users/ppaccaud/coderepos/olaf-xdlc/your-repos/air/jal-int/cui_jal_int/src/main/java/com/amadeus/edc/jal/international/air/controller/api/IntActionHandler.java'

results = mapper.map_paths([test_file])

print("File analysis result:")
print(json.dumps(results['files'][0]['map'], indent=2))
