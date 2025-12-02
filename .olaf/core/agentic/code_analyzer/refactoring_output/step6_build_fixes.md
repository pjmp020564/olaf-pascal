# Step 6: Build Fixes

## Analysis of Breakage

After mechanical extraction, the following issues need to be fixed:

### Issue 1: Undefined Functions in seed.go
`seed.go` calls 4 functions that have been moved to other files:
- `loadSeedFile()` - moved to seed_io.go
- `validateSeed()` - moved to seed_validation.go  
- `detectCurrentGitRepo()` - moved to seed_git.go
- `promptForSeed()` - moved to seed_prompt.go

### Issue 2: Unused Imports
All extracted files have all the original imports, but most are unused.

## Fixes Required

### Fix 1: Update seed.go Imports

Since all files are in the same package (`config`), NO import changes needed!
Go allows calling functions across files in the same package without imports.

**Status**: ✅ NO ACTION NEEDED

### Fix 2: Clean Up Unused Imports in Extracted Files

#### seed_io.go
**Needed imports**:
```go
import (
	"encoding/json"
	"os"
	"strings"
	
	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
)
```

**Remove**: bufio, errors, fmt, os/exec, path/filepath, githubx, util

#### seed_validation.go  
**Needed imports**:
```go
import (
	"errors"
	"fmt"
	"strings"
	
	githubx "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/githubx"
	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
)
```

**Remove**: bufio, encoding/json, os, os/exec, path/filepath, util

#### seed_git.go
**Needed imports**:
```go
import (
	"errors"
	"fmt"
	"os/exec"
	"strings"
	
	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
	util "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/util"
)
```

**Remove**: bufio, encoding/json, os, path/filepath, githubx

#### seed_prompt.go
**Needed imports**:
```go
import (
	"bufio"
	"errors"
	"fmt"
	"os"
	"strings"
	
	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
)
```

**Remove**: encoding/json, os/exec, path/filepath, githubx, util

**Note**: promptForSeed() calls validateSeed(), which is in seed_validation.go, but since they're in the same package, no import needed.

#### seed.go
**Remove unused imports**:
- `bufio` (was only used in promptForSeed)
- `os/exec` (was only used in detectCurrentGitRepo)  
- `util` (was only used in detectCurrentGitRepo)
- `githubx` (was only used in validateSeed)

**Keep**:
```go
import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	
	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
)
```

## Build Validation

After applying these fixes:

```bash
cd extracted/
go build .
```

Expected result: ✅ BUILD SUCCESS

All functions are in the same package, so Go will find them automatically.

## Summary

The key insight: **Same package = no imports needed!**

Since all files are `package config`, they can call each other's functions directly. We only need to clean up unused imports to avoid Go compiler warnings.
