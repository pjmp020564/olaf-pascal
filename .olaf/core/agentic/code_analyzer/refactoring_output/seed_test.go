package config

import (
	"encoding/json"
	"os"
	"path/filepath"
	"testing"

	"github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
)

// ============================================================================
// CHARACTERIZATION TESTS
// These tests capture the current behavior of seed.go before refactoring
// ============================================================================

func TestResolveSeed_LocalFileExists(t *testing.T) {
	// Setup: Create a temporary local config file
	tmpDir := t.TempDir()
	localConfigPath := filepath.Join(tmpDir, "olaf-config.json")
	
	testSeed := &model.Seed{
		Seed: "test-org/test-repo",
	}
	data, _ := json.Marshal(testSeed)
	os.WriteFile(localConfigPath, data, 0644)
	
	// Change to temp directory
	originalWd, _ := os.Getwd()
	os.Chdir(tmpDir)
	defer os.Chdir(originalWd)
	
	// Execute
	result, err := ResolveSeed()
	
	// Verify: Should load from local file
	if err != nil {
		t.Errorf("ResolveSeed failed: %v", err)
	}
	if result.Seed != "test-org/test-repo" {
		t.Errorf("Expected seed 'test-org/test-repo', got '%s'", result.Seed)
	}
}

func TestResolveSeed_GlobalFallback(t *testing.T) {
	// Setup: No local file, create global config
	tmpDir := t.TempDir()
	
	// Mock global config directory
	globalDir := filepath.Join(tmpDir, ".olaf")
	os.MkdirAll(globalDir, 0755)
	globalConfigPath := filepath.Join(globalDir, "olaf-config.json")
	
	testSeed := &model.Seed{
		Seed: "global-org/global-repo",
	}
	data, _ := json.Marshal(testSeed)
	os.WriteFile(globalConfigPath, data, 0644)
	
	// Set HOME to temp dir
	originalHome := os.Getenv("HOME")
	os.Setenv("HOME", tmpDir)
	defer os.Setenv("HOME", originalHome)
	
	// Change to different directory (no local config)
	workDir := filepath.Join(tmpDir, "work")
	os.MkdirAll(workDir, 0755)
	originalWd, _ := os.Getwd()
	os.Chdir(workDir)
	defer os.Chdir(originalWd)
	
	// Execute
	result, err := ResolveSeed()
	
	// Verify: Should load from global config
	if err != nil {
		t.Errorf("ResolveSeed failed: %v", err)
	}
	if result.Seed != "global-org/global-repo" {
		t.Errorf("Expected seed 'global-org/global-repo', got '%s'", result.Seed)
	}
}

func TestResolveSeed_GitDetectionFallback(t *testing.T) {
	// This test would require mocking git command execution
	// For now, we document the expected behavior:
	// When no local/global config exists, ResolveSeed should:
	// 1. Call detectCurrentGitRepo()
	// 2. If git remote found, validate and use it
	// 3. Save to local config
	
	t.Skip("Requires git command mocking - implement with GitCommandRunner interface")
}

func TestResolveSeed_PromptFallback(t *testing.T) {
	// This test would require mocking user input
	// For now, we document the expected behavior:
	// When no config and no git repo, ResolveSeed should:
	// 1. Call promptForSeed()
	// 2. Validate user input
	// 3. Save to local config
	
	t.Skip("Requires stdin mocking - implement with UserPrompter interface")
}

func TestValidateSeed_ValidGitHub(t *testing.T) {
	// Test valid GitHub seed formats
	validSeeds := []string{
		"octocat/hello-world",
		"microsoft/vscode",
		"my-org/my-repo",
	}
	
	for _, seed := range validSeeds {
		err := validateSeed(seed)
		if err != nil {
			t.Errorf("validateSeed(%s) failed: %v", seed, err)
		}
	}
}

func TestValidateSeed_InvalidFormat(t *testing.T) {
	// Test invalid seed formats
	invalidSeeds := []string{
		"",                    // empty
		"no-slash",            // missing org/repo separator
		"too/many/slashes",    // too many parts
		"../path-traversal",   // security issue
		"org/",                // missing repo
		"/repo",               // missing org
	}
	
	for _, seed := range invalidSeeds {
		err := validateSeed(seed)
		if err == nil {
			t.Errorf("validateSeed(%s) should have failed but didn't", seed)
		}
	}
}

func TestDetectCurrentGitRepo_Success(t *testing.T) {
	// This test requires git command execution
	// For now, document expected behavior:
	// 1. Run: git config --get remote.origin.url
	// 2. Parse URL to extract org/repo
	// 3. Return seed string
	
	t.Skip("Requires git command mocking - implement with GitCommandRunner interface")
}

func TestLoadSeedFile_ValidJSON(t *testing.T) {
	// Setup: Create valid JSON config
	tmpDir := t.TempDir()
	configPath := filepath.Join(tmpDir, "test-config.json")
	
	testSeed := &model.Seed{
		Seed: "test-org/test-repo",
	}
	data, _ := json.Marshal(testSeed)
	os.WriteFile(configPath, data, 0644)
	
	// Execute
	result, err := loadSeedFile(configPath)
	
	// Verify
	if err != nil {
		t.Errorf("loadSeedFile failed: %v", err)
	}
	if result.Seed != "test-org/test-repo" {
		t.Errorf("Expected seed 'test-org/test-repo', got '%s'", result.Seed)
	}
}

func TestLoadSeedFile_InvalidJSON(t *testing.T) {
	// Setup: Create invalid JSON
	tmpDir := t.TempDir()
	configPath := filepath.Join(tmpDir, "invalid-config.json")
	os.WriteFile(configPath, []byte("not valid json {{{"), 0644)
	
	// Execute
	_, err := loadSeedFile(configPath)
	
	// Verify: Should return error
	if err == nil {
		t.Error("loadSeedFile should have failed on invalid JSON")
	}
}

func TestLoadSeedFile_FileNotFound(t *testing.T) {
	// Execute
	_, err := loadSeedFile("/nonexistent/path/config.json")
	
	// Verify: Should return error
	if err == nil {
		t.Error("loadSeedFile should have failed on missing file")
	}
}

func TestPromptForSeed_UserInput(t *testing.T) {
	// This test requires mocking stdin/stdout
	// For now, document expected behavior:
	// 1. Display prompt to user
	// 2. Read user input
	// 3. Validate input
	// 4. Return validated seed
	
	t.Skip("Requires stdin/stdout mocking - implement with UserPrompter interface")
}

func TestSaveSeed_Success(t *testing.T) {
	// Setup
	tmpDir := t.TempDir()
	configPath := filepath.Join(tmpDir, "save-test-config.json")
	
	testSeed := &model.Seed{
		Seed: "save-org/save-repo",
	}
	
	// Execute
	err := SaveSeed(configPath, testSeed)
	
	// Verify: File should exist and contain correct data
	if err != nil {
		t.Errorf("SaveSeed failed: %v", err)
	}
	
	// Read back and verify
	data, _ := os.ReadFile(configPath)
	var loaded model.Seed
	json.Unmarshal(data, &loaded)
	
	if loaded.Seed != "save-org/save-repo" {
		t.Errorf("Saved seed mismatch: expected 'save-org/save-repo', got '%s'", loaded.Seed)
	}
}

func TestEnsureGlobalSeed_CreatesDirectory(t *testing.T) {
	// Setup: Clean home directory
	tmpDir := t.TempDir()
	originalHome := os.Getenv("HOME")
	os.Setenv("HOME", tmpDir)
	defer os.Setenv("HOME", originalHome)
	
	testSeed := &model.Seed{
		Seed: "ensure-org/ensure-repo",
	}
	
	// Execute
	err := ensureGlobalSeed(testSeed)
	
	// Verify: Directory and file should be created
	if err != nil {
		t.Errorf("ensureGlobalSeed failed: %v", err)
	}
	
	globalPath := filepath.Join(tmpDir, ".olaf", "olaf-config.json")
	if _, err := os.Stat(globalPath); os.IsNotExist(err) {
		t.Error("Global config file was not created")
	}
}
