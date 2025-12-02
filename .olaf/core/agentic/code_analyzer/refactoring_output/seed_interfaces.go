package config

import (
	"os"
)

// ============================================================================
// DEPENDENCY INJECTION INTERFACES
// These interfaces allow us to test functions in isolation by mocking
// external dependencies (file system, git commands, HTTP, user input)
// ============================================================================

// FileReader abstracts file reading operations
// This allows testing of loadSeedFile without actual file I/O
type FileReader interface {
	// ReadFile reads the entire file and returns its contents
	ReadFile(path string) ([]byte, error)
	
	// FileExists checks if a file exists at the given path
	FileExists(path string) bool
}

// FileWriter abstracts file writing operations
// This allows testing of SaveSeed without actual file I/O
type FileWriter interface {
	// WriteFile writes data to a file with given permissions
	WriteFile(path string, data []byte, perm os.FileMode) error
	
	// MkdirAll creates directory structure
	MkdirAll(path string, perm os.FileMode) error
}

// GitCommandRunner abstracts git command execution
// This allows testing of detectCurrentGitRepo without running actual git commands
type GitCommandRunner interface {
	// GetRemoteURL returns the URL of the git remote (typically "origin")
	GetRemoteURL(remoteName string) (string, error)
	
	// IsGitRepository checks if current directory is in a git repository
	IsGitRepository() bool
}

// HTTPClient abstracts HTTP operations for GitHub API validation
// This allows testing of validateSeed without making actual HTTP requests
type HTTPClient interface {
	// ValidateRepository checks if org/repo exists on GitHub
	ValidateRepository(org, repo string) error
	
	// ParseSeed parses a seed string into org and repo components
	ParseSeed(seed string) (org string, repo string, err error)
}

// UserPrompter abstracts user interaction
// This allows testing of promptForSeed without actual stdin/stdout
type UserPrompter interface {
	// Prompt displays a message and waits for user input
	Prompt(message string) (string, error)
	
	// PromptWithDefault displays a message with a default value
	PromptWithDefault(message string, defaultValue string) (string, error)
	
	// Confirm asks a yes/no question
	Confirm(message string) (bool, error)
}

// ============================================================================
// CONCRETE IMPLEMENTATIONS (Production)
// ============================================================================

// OsFileReader implements FileReader using standard os package
type OsFileReader struct{}

func (r *OsFileReader) ReadFile(path string) ([]byte, error) {
	return os.ReadFile(path)
}

func (r *OsFileReader) FileExists(path string) bool {
	_, err := os.Stat(path)
	return err == nil
}

// OsFileWriter implements FileWriter using standard os package
type OsFileWriter struct{}

func (w *OsFileWriter) WriteFile(path string, data []byte, perm os.FileMode) error {
	return os.WriteFile(path, data, perm)
}

func (w *OsFileWriter) MkdirAll(path string, perm os.FileMode) error {
	return os.MkdirAll(path, perm)
}

// ExecGitCommandRunner implements GitCommandRunner using os/exec
type ExecGitCommandRunner struct{}

func (g *ExecGitCommandRunner) GetRemoteURL(remoteName string) (string, error) {
	// Implementation would use exec.Command("git", "config", "--get", "remote.origin.url")
	// Moved from detectCurrentGitRepo function
	return "", nil
}

func (g *ExecGitCommandRunner) IsGitRepository() bool {
	// Check if .git directory exists or git rev-parse succeeds
	return false
}

// HTTPHTTPClient implements HTTPClient using net/http
type HTTPHTTPClient struct{}

func (v *HTTPHTTPClient) ValidateRepository(org, repo string) error {
	// Implementation would make HTTP request to GitHub API
	// Moved from validateSeed function
	return nil
}

func (v *HTTPHTTPClient) ParseSeed(seed string) (string, string, error) {
	// Parse "org/repo" format
	// Validate format before making API call
	return "", "", nil
}

// StdinUserPrompter implements UserPrompter using bufio.Reader
type StdinUserPrompter struct{}

func (p *StdinUserPrompter) Prompt(message string) (string, error) {
	// Implementation would use bufio.NewReader(os.Stdin)
	// Moved from promptForSeed function
	return "", nil
}

func (p *StdinUserPrompter) PromptWithDefault(message string, defaultValue string) (string, error) {
	// Display message with default, read input, return default if empty
	return "", nil
}

func (p *StdinUserPrompter) Confirm(message string) (bool, error) {
	// Ask yes/no question and parse response
	return false, nil
}

// ============================================================================
// CONSTRUCTOR FOR PRODUCTION USE
// ============================================================================

// NewProductionDependencies creates concrete implementations for production
func NewProductionDependencies() (FileReader, FileWriter, GitCommandRunner, HTTPClient, UserPrompter) {
	return &OsFileReader{},
		&OsFileWriter{},
		&ExecGitCommandRunner{},
		&HTTPHTTPClient{},
		&StdinUserPrompter{}
}
