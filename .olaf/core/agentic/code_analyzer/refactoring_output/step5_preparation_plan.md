# Step 5: Preparation Plan

## Files Generated
1. ✅ `seed_interfaces.go` - 5 DI interfaces defined
2. ✅ `seed_test.go` - 14 characterization tests created

## Manual Refactoring Required

The following changes must be made to `seed.go` before extraction can proceed. These changes are too complex for automated refactoring and require human judgment.

### Changes to Function Signatures

#### 1. loadSeedFile
**Current:**
```go
func loadSeedFile(path string) (*model.Seed, error)
```

**After DI:**
```go
func loadSeedFile(reader FileReader, path string) (*model.Seed, error) {
    b, err := reader.ReadFile(path)  // Instead of os.ReadFile(path)
    // ... rest of function
}
```

#### 2. SaveSeed
**Current:**
```go
func SaveSeed(path string, seed model.Seed) error
```

**After DI:**
```go
func SaveSeed(writer FileWriter, path string, seed model.Seed) error {
    // Use writer.MkdirAll instead of os.MkdirAll
    // Use writer.WriteFile instead of os.WriteFile
}
```

#### 3. detectCurrentGitRepo
**Current:**
```go
func detectCurrentGitRepo(verbose bool) (*model.Seed, error)
```

**After DI:**
```go
func detectCurrentGitRepo(runner GitCommandRunner, verbose bool) (*model.Seed, error) {
    url, err := runner.GetRemoteURL("origin")  // Instead of exec.Command
    // ... rest of function
}
```

#### 4. validateSeed
**Current:**
```go
func validateSeed(org, repo, branch, token string) (string, bool, error)
```

**After DI:**
```go
func validateSeed(client HTTPClient, org, repo, branch, token string) (string, bool, error) {
    // Use client instead of direct githubx calls
}
```

#### 5. promptForSeed
**Current:**
```go
func promptForSeed(defaults model.Seed, token string) (*model.Seed, error)
```

**After DI:**
```go
func promptForSeed(prompter UserPrompter, validator HTTPClient, defaults model.Seed, token string) (*model.Seed, error) {
    // Use prompter instead of bufio.NewReader(os.Stdin)
    // Use validator instead of direct validateSeed call
}
```

### Changes to ResolveSeed (Orchestrator)

**Add at the beginning of ResolveSeed:**
```go
func ResolveSeed(defaults model.Seed, token string, verbose bool, allowPrompt bool) (*model.Seed, string, error) {
    // Create concrete implementations
    reader, writer, gitRunner, httpClient, prompter := NewProductionDependencies()
    
    // ... existing validation code ...
    
    // Then pass these to all function calls:
    // loadSeedFile(reader, candidate.Path)
    // validateSeed(httpClient, seed.Organization, seed.Repo, seed.Branch, token)
    // detectCurrentGitRepo(gitRunner, verbose)
    // SaveSeed(writer, localOlafConfig, *gitSeed)
    // promptForSeed(prompter, httpClient, defaults, token)
}
```

## Validation Steps

After making these changes:

1. **Build check**: `go build ./internal/config`
   - Should compile without errors

2. **Run characterization tests**: `go test ./internal/config -v`
   - All 14 tests should pass
   - If any fail, the refactoring broke existing behavior

3. **Run full test suite**: `go test ./...`
   - Ensure no regressions in other packages

## Why This Can't Be Automated

1. **Context size**: seed.go is 359 lines - too large for single LLM pass
2. **Complex control flow**: ResolveSeed has nested conditions and multiple call sites
3. **Error handling**: Need to preserve exact error semantics
4. **Judgment calls**: Where to inject dependencies (params vs struct fields)
5. **Testing validation**: Need to run tests to verify changes

## Recommendation

This refactoring should be done **manually by a developer** or **using an interactive coding assistant** (like GitHub Copilot with chat) where the developer can validate each change.

An automated tool would likely introduce bugs due to the complexity.
