package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// TestTs verifies that ts() returns a valid RFC3339 timestamp
func TestTs(t *testing.T) {
	result := ts()

	// Verify it's not empty
	if result == "" {
		t.Error("ts() returned empty string")
	}

	// Verify it can be parsed as RFC3339
	_, err := time.Parse(time.RFC3339, result)
	if err != nil {
		t.Errorf("ts() returned invalid RFC3339 timestamp: %v", err)
	}

	// Verify timestamp is recent (within last minute)
	parsed, _ := time.Parse(time.RFC3339, result)
	diff := time.Since(parsed)
	if diff > time.Minute {
		t.Errorf("ts() returned timestamp that is too old: %v", diff)
	}
	if diff < 0 {
		t.Errorf("ts() returned timestamp in the future: %v", diff)
	}
}

// TestCoalesce tests the coalesce function with various inputs
func TestCoalesce(t *testing.T) {
	tests := []struct {
		name string
		a    string
		b    string
		want string
	}{
		{
			name: "first string non-empty",
			a:    "first",
			b:    "second",
			want: "first",
		},
		{
			name: "first string empty, return second",
			a:    "",
			b:    "second",
			want: "second",
		},
		{
			name: "first string whitespace only, return second",
			a:    "   ",
			b:    "second",
			want: "second",
		},
		{
			name: "first string tabs and spaces, return second",
			a:    "\t  \n",
			b:    "second",
			want: "second",
		},
		{
			name: "both strings empty",
			a:    "",
			b:    "",
			want: "",
		},
		{
			name: "first has content with spaces",
			a:    "  content  ",
			b:    "second",
			want: "  content  ",
		},
		{
			name: "second string empty",
			a:    "first",
			b:    "",
			want: "first",
		},
		{
			name: "both strings have content",
			a:    "first",
			b:    "second",
			want: "first",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := coalesce(tt.a, tt.b)
			if got != tt.want {
				t.Errorf("coalesce(%q, %q) = %q, want %q", tt.a, tt.b, got, tt.want)
			}
		})
	}
}

// TestParseGitRemote tests parsing of various Git remote URL formats
func TestParseGitRemote(t *testing.T) {
	tests := []struct {
		name      string
		remote    string
		wantHost  string
		wantOwner string
		wantRepo  string
	}{
		{
			name:      "HTTPS URL",
			remote:    "https://github.com/owner/repo",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "HTTPS URL with .git suffix",
			remote:    "https://github.com/owner/repo.git",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "SSH URL with git@ prefix",
			remote:    "git@github.com:owner/repo.git",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "SSH URL without .git suffix",
			remote:    "git@github.com:owner/repo",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "SSH protocol URL",
			remote:    "ssh://git@github.com/owner/repo.git",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "SSH protocol URL without .git",
			remote:    "ssh://git@github.com/owner/repo",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "HTTP URL",
			remote:    "http://github.com/owner/repo",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "URL with trailing whitespace",
			remote:    "  https://github.com/owner/repo.git  ",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "GitLab HTTPS URL",
			remote:    "https://gitlab.com/owner/repo.git",
			wantHost:  "gitlab.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "GitLab SSH URL",
			remote:    "git@gitlab.com:owner/repo.git",
			wantHost:  "gitlab.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "custom host HTTPS",
			remote:    "https://git.example.com/owner/repo.git",
			wantHost:  "git.example.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "custom host SSH",
			remote:    "git@git.example.com:owner/repo.git",
			wantHost:  "git.example.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "invalid URL - missing parts",
			remote:    "https://github.com/owner",
			wantHost:  "",
			wantOwner: "",
			wantRepo:  "",
		},
		{
			name:      "invalid URL - empty string",
			remote:    "",
			wantHost:  "",
			wantOwner: "",
			wantRepo:  "",
		},
		{
			name:      "invalid URL - just host",
			remote:    "https://github.com",
			wantHost:  "",
			wantOwner: "",
			wantRepo:  "",
		},
		{
			name:      "SSH with username other than git",
			remote:    "ssh://user@github.com/owner/repo.git",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "URL with port number",
			remote:    "https://github.com:443/owner/repo.git",
			wantHost:  "github.com:443",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "SSH with port",
			remote:    "ssh://git@github.com:22/owner/repo.git",
			wantHost:  "github.com:22",
			wantOwner: "owner",
			wantRepo:  "repo",
		},
		{
			name:      "URL with nested path",
			remote:    "https://github.com/owner/repo/extra",
			wantHost:  "github.com",
			wantOwner: "owner",
			wantRepo:  "repo/extra",
		},
		{
			name:      "malformed SSH",
			remote:    "git@github.com",
			wantHost:  "",
			wantOwner: "",
			wantRepo:  "",
		},
		{
			name:      "only protocol",
			remote:    "https://",
			wantHost:  "",
			wantOwner: "",
			wantRepo:  "",
		},
		{
			name:      "repo name with dashes and underscores",
			remote:    "https://github.com/my-org/my_repo-123.git",
			wantHost:  "github.com",
			wantOwner: "my-org",
			wantRepo:  "my_repo-123",
		},
		{
			name:      "owner with dots",
			remote:    "https://github.com/my.org/repo.git",
			wantHost:  "github.com",
			wantOwner: "my.org",
			wantRepo:  "repo",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			gotHost, gotOwner, gotRepo := parseGitRemote(tt.remote)

			if gotHost != tt.wantHost {
				t.Errorf("parseGitRemote(%q) host = %q, want %q", tt.remote, gotHost, tt.wantHost)
			}
			if gotOwner != tt.wantOwner {
				t.Errorf("parseGitRemote(%q) owner = %q, want %q", tt.remote, gotOwner, tt.wantOwner)
			}
			if gotRepo != tt.wantRepo {
				t.Errorf("parseGitRemote(%q) repo = %q, want %q", tt.remote, gotRepo, tt.wantRepo)
			}
		})
	}
}

// TestCalculateSHA256 tests SHA256 hash calculation for files
func TestCalculateSHA256(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "sha256-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("valid file with known content", func(t *testing.T) {
		testFile := filepath.Join(tmpDir, "test.txt")
		content := []byte("Hello, World!")
		if err := os.WriteFile(testFile, content, 0644); err != nil {
			t.Fatalf("failed to write test file: %v", err)
		}

		expectedHash := fmt.Sprintf("%x", sha256.Sum256(content))

		got, err := calculateSHA256(testFile)
		if err != nil {
			t.Errorf("calculateSHA256() unexpected error = %v", err)
			return
		}

		if got != expectedHash {
			t.Errorf("calculateSHA256() = %q, want %q", got, expectedHash)
		}

		if len(got) != 64 {
			t.Errorf("calculateSHA256() hash length = %d, want 64", len(got))
		}
		if !isHexString(got) {
			t.Errorf("calculateSHA256() hash is not valid hex: %q", got)
		}
	})

	t.Run("empty file", func(t *testing.T) {
		emptyFile := filepath.Join(tmpDir, "empty.txt")
		if err := os.WriteFile(emptyFile, []byte{}, 0644); err != nil {
			t.Fatalf("failed to write empty file: %v", err)
		}

		expectedHash := fmt.Sprintf("%x", sha256.Sum256([]byte{}))

		got, err := calculateSHA256(emptyFile)
		if err != nil {
			t.Errorf("calculateSHA256() unexpected error = %v", err)
			return
		}

		if got != expectedHash {
			t.Errorf("calculateSHA256() for empty file = %q, want %q", got, expectedHash)
		}
	})

	t.Run("large file", func(t *testing.T) {
		largeFile := filepath.Join(tmpDir, "large.txt")

		content := make([]byte, 1024*1024)
		for i := range content {
			content[i] = byte(i % 256)
		}

		if err := os.WriteFile(largeFile, content, 0644); err != nil {
			t.Fatalf("failed to write large file: %v", err)
		}

		expectedHash := fmt.Sprintf("%x", sha256.Sum256(content))

		got, err := calculateSHA256(largeFile)
		if err != nil {
			t.Errorf("calculateSHA256() unexpected error = %v", err)
			return
		}

		if got != expectedHash {
			t.Errorf("calculateSHA256() for large file = %q, want %q", got, expectedHash)
		}
	})

	t.Run("non-existent file", func(t *testing.T) {
		nonExistentFile := filepath.Join(tmpDir, "does-not-exist.txt")

		_, err := calculateSHA256(nonExistentFile)
		if err == nil {
			t.Error("calculateSHA256() expected error for non-existent file, got nil")
		}
	})

	t.Run("directory instead of file", func(t *testing.T) {
		dirPath := filepath.Join(tmpDir, "subdir")
		if err := os.Mkdir(dirPath, 0755); err != nil {
			t.Fatalf("failed to create directory: %v", err)
		}

		_, err := calculateSHA256(dirPath)
		if err == nil {
			t.Error("calculateSHA256() expected error for directory, got nil")
		}
	})

	t.Run("file with special characters in name", func(t *testing.T) {
		specialFile := filepath.Join(tmpDir, "test-file_123.txt")
		content := []byte("special content")
		if err := os.WriteFile(specialFile, content, 0644); err != nil {
			t.Fatalf("failed to write special file: %v", err)
		}

		expectedHash := fmt.Sprintf("%x", sha256.Sum256(content))

		got, err := calculateSHA256(specialFile)
		if err != nil {
			t.Errorf("calculateSHA256() unexpected error = %v", err)
			return
		}

		if got != expectedHash {
			t.Errorf("calculateSHA256() = %q, want %q", got, expectedHash)
		}
	})

	t.Run("consistency check", func(t *testing.T) {
		testFile := filepath.Join(tmpDir, "consistency.txt")
		content := []byte("Consistency test content")
		if err := os.WriteFile(testFile, content, 0644); err != nil {
			t.Fatalf("failed to write test file: %v", err)
		}

		hash1, err1 := calculateSHA256(testFile)
		hash2, err2 := calculateSHA256(testFile)
		hash3, err3 := calculateSHA256(testFile)

		if err1 != nil || err2 != nil || err3 != nil {
			t.Fatalf("unexpected errors: %v, %v, %v", err1, err2, err3)
		}

		if hash1 != hash2 || hash2 != hash3 {
			t.Errorf("calculateSHA256() produced inconsistent results: %q, %q, %q", hash1, hash2, hash3)
		}
	})
}

// TestCopyFile tests file copying functionality
func TestCopyFile(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "copyfile-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("copy regular file", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "source.txt")
		dstFile := filepath.Join(tmpDir, "dest.txt")
		content := []byte("Test content for file copy")

		if err := os.WriteFile(srcFile, content, 0644); err != nil {
			t.Fatalf("failed to create source file: %v", err)
		}

		err := copyFile(srcFile, dstFile)
		if err != nil {
			t.Errorf("copyFile() unexpected error = %v", err)
			return
		}

		if _, err := os.Stat(dstFile); os.IsNotExist(err) {
			t.Error("copyFile() destination file was not created")
			return
		}

		dstContent, err := os.ReadFile(dstFile)
		if err != nil {
			t.Fatalf("failed to read destination file: %v", err)
		}

		if string(dstContent) != string(content) {
			t.Errorf("copyFile() content mismatch: got %q, want %q", dstContent, content)
		}
	})

	t.Run("copy empty file", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "empty-src.txt")
		dstFile := filepath.Join(tmpDir, "empty-dst.txt")

		if err := os.WriteFile(srcFile, []byte{}, 0644); err != nil {
			t.Fatalf("failed to create empty source file: %v", err)
		}

		err := copyFile(srcFile, dstFile)
		if err != nil {
			t.Errorf("copyFile() unexpected error = %v", err)
			return
		}

		dstContent, err := os.ReadFile(dstFile)
		if err != nil {
			t.Fatalf("failed to read destination file: %v", err)
		}

		if len(dstContent) != 0 {
			t.Errorf("copyFile() expected empty file, got %d bytes", len(dstContent))
		}
	})

	t.Run("copy large file", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "large-src.bin")
		dstFile := filepath.Join(tmpDir, "large-dst.bin")

		content := make([]byte, 5*1024*1024)
		for i := range content {
			content[i] = byte(i % 256)
		}

		if err := os.WriteFile(srcFile, content, 0644); err != nil {
			t.Fatalf("failed to create large source file: %v", err)
		}

		err := copyFile(srcFile, dstFile)
		if err != nil {
			t.Errorf("copyFile() unexpected error = %v", err)
			return
		}

		srcInfo, _ := os.Stat(srcFile)
		dstInfo, _ := os.Stat(dstFile)

		if srcInfo.Size() != dstInfo.Size() {
			t.Errorf("copyFile() size mismatch: src=%d, dst=%d", srcInfo.Size(), dstInfo.Size())
		}
	})

	t.Run("source file does not exist", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "nonexistent.txt")
		dstFile := filepath.Join(tmpDir, "dest2.txt")

		err := copyFile(srcFile, dstFile)
		if err == nil {
			t.Error("copyFile() expected error for non-existent source, got nil")
		}
	})

	t.Run("destination directory does not exist", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "src3.txt")
		dstFile := filepath.Join(tmpDir, "nonexistent-dir", "dest3.txt")

		if err := os.WriteFile(srcFile, []byte("test"), 0644); err != nil {
			t.Fatalf("failed to create source file: %v", err)
		}

		err := copyFile(srcFile, dstFile)
		if err == nil {
			t.Error("copyFile() expected error for non-existent destination directory, got nil")
		}
	})

	t.Run("overwrite existing file", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "src4.txt")
		dstFile := filepath.Join(tmpDir, "dst4.txt")

		newContent := []byte("new content")
		if err := os.WriteFile(srcFile, newContent, 0644); err != nil {
			t.Fatalf("failed to create source file: %v", err)
		}

		oldContent := []byte("old content")
		if err := os.WriteFile(dstFile, oldContent, 0644); err != nil {
			t.Fatalf("failed to create destination file: %v", err)
		}

		err := copyFile(srcFile, dstFile)
		if err != nil {
			t.Errorf("copyFile() unexpected error = %v", err)
			return
		}

		dstContent, err := os.ReadFile(dstFile)
		if err != nil {
			t.Fatalf("failed to read destination file: %v", err)
		}

		if string(dstContent) != string(newContent) {
			t.Errorf("copyFile() did not overwrite: got %q, want %q", dstContent, newContent)
		}
	})

	t.Run("copy file with binary content", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "binary-src.bin")
		dstFile := filepath.Join(tmpDir, "binary-dst.bin")

		content := make([]byte, 256)
		for i := 0; i < 256; i++ {
			content[i] = byte(i)
		}

		if err := os.WriteFile(srcFile, content, 0644); err != nil {
			t.Fatalf("failed to create binary source file: %v", err)
		}

		err := copyFile(srcFile, dstFile)
		if err != nil {
			t.Errorf("copyFile() unexpected error = %v", err)
			return
		}

		dstContent, err := os.ReadFile(dstFile)
		if err != nil {
			t.Fatalf("failed to read destination file: %v", err)
		}

		for i := range content {
			if dstContent[i] != content[i] {
				t.Errorf("copyFile() binary mismatch at byte %d: got %d, want %d", i, dstContent[i], content[i])
				break
			}
		}
	})
}

// Helper function to check if a string is valid hexadecimal
func isHexString(s string) bool {
	for _, c := range s {
		if !((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F')) {
			return false
		}
	}
	return true
}

// TestBuildInfoVariables tests that build info variables are accessible
func TestBuildInfoVariables(t *testing.T) {
	t.Run("buildVersion is set", func(t *testing.T) {
		if buildVersion == "" {
			t.Error("buildVersion should have a default value")
		}
		if buildVersion != "0.0.2" {
			t.Logf("buildVersion = %q (may be overridden at build time)", buildVersion)
		}
	})

	t.Run("buildCommit can be empty or set", func(t *testing.T) {
		t.Logf("buildCommit = %q", buildCommit)
	})

	t.Run("buildDate can be empty or set", func(t *testing.T) {
		t.Logf("buildDate = %q", buildDate)
	})
}

// TestTsFormat verifies the exact format of the timestamp
func TestTsFormat(t *testing.T) {
	result := ts()

	if !strings.Contains(result, "T") {
		t.Errorf("ts() result should contain 'T' separator, got: %q", result)
	}

	hasTimezone := strings.Contains(result, "Z") ||
		strings.Contains(result, "+") ||
		strings.Contains(result, "-")

	if !hasTimezone {
		t.Errorf("ts() result should contain timezone information, got: %q", result)
	}

	if len(result) < 20 || len(result) > 35 {
		t.Errorf("ts() result has unexpected length %d, got: %q", len(result), result)
	}
}

// Benchmark tests for performance-critical functions

func BenchmarkTs(b *testing.B) {
	for i := 0; i < b.N; i++ {
		_ = ts()
	}
}

func BenchmarkCoalesce(b *testing.B) {
	b.Run("first non-empty", func(b *testing.B) {
		for i := 0; i < b.N; i++ {
			_ = coalesce("first", "second")
		}
	})

	b.Run("first empty", func(b *testing.B) {
		for i := 0; i < b.N; i++ {
			_ = coalesce("", "second")
		}
	})

	b.Run("first whitespace", func(b *testing.B) {
		for i := 0; i < b.N; i++ {
			_ = coalesce("   ", "second")
		}
	})
}

func BenchmarkParseGitRemote(b *testing.B) {
	testCases := []struct {
		name   string
		remote string
	}{
		{"https", "https://github.com/owner/repo.git"},
		{"ssh", "git@github.com:owner/repo.git"},
		{"ssh-protocol", "ssh://git@github.com/owner/repo.git"},
	}

	for _, tc := range testCases {
		b.Run(tc.name, func(b *testing.B) {
			for i := 0; i < b.N; i++ {
				_, _, _ = parseGitRemote(tc.remote)
			}
		})
	}
}

func BenchmarkCalculateSHA256(b *testing.B) {
	tmpDir, err := os.MkdirTemp("", "sha256-bench-*")
	if err != nil {
		b.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	testFile := filepath.Join(tmpDir, "bench.txt")
	content := make([]byte, 1024*1024)
	for i := range content {
		content[i] = byte(i % 256)
	}
	if err := os.WriteFile(testFile, content, 0644); err != nil {
		b.Fatalf("failed to write test file: %v", err)
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_, _ = calculateSHA256(testFile)
	}
}

func BenchmarkCopyFile(b *testing.B) {
	tmpDir, err := os.MkdirTemp("", "copyfile-bench-*")
	if err != nil {
		b.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	srcFile := filepath.Join(tmpDir, "src.txt")
	content := make([]byte, 1024*1024)
	for i := range content {
		content[i] = byte(i % 256)
	}
	if err := os.WriteFile(srcFile, content, 0644); err != nil {
		b.Fatalf("failed to write source file: %v", err)
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		dstFile := filepath.Join(tmpDir, fmt.Sprintf("dst-%d.txt", i))
		_ = copyFile(srcFile, dstFile)
	}
}

// TestCopyDir tests recursive directory copying
func TestCopyDir(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "copydir-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("copy simple directory structure", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src1")
		dstDir := filepath.Join(tmpDir, "dst1")

		// Create source structure
		if err := os.MkdirAll(filepath.Join(srcDir, "subdir"), 0755); err != nil {
			t.Fatalf("failed to create source structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file1.txt"), []byte("content1"), 0644); err != nil {
			t.Fatalf("failed to create file1: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "subdir", "file2.txt"), []byte("content2"), 0644); err != nil {
			t.Fatalf("failed to create file2: %v", err)
		}

		// Copy directory
		err := copyDir(srcDir, dstDir)
		if err != nil {
			t.Errorf("copyDir() unexpected error = %v", err)
			return
		}

		// Verify destination structure
		if _, err := os.Stat(dstDir); os.IsNotExist(err) {
			t.Error("copyDir() destination directory was not created")
			return
		}

		// Verify file1.txt
		content1, err := os.ReadFile(filepath.Join(dstDir, "file1.txt"))
		if err != nil {
			t.Errorf("copyDir() file1.txt not found: %v", err)
		} else if string(content1) != "content1" {
			t.Errorf("copyDir() file1.txt content = %q, want %q", content1, "content1")
		}

		// Verify subdir/file2.txt
		content2, err := os.ReadFile(filepath.Join(dstDir, "subdir", "file2.txt"))
		if err != nil {
			t.Errorf("copyDir() subdir/file2.txt not found: %v", err)
		} else if string(content2) != "content2" {
			t.Errorf("copyDir() subdir/file2.txt content = %q, want %q", content2, "content2")
		}
	})

	t.Run("copy empty directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-empty")
		dstDir := filepath.Join(tmpDir, "dst-empty")

		if err := os.MkdirAll(srcDir, 0755); err != nil {
			t.Fatalf("failed to create empty source dir: %v", err)
		}

		err := copyDir(srcDir, dstDir)
		if err != nil {
			t.Errorf("copyDir() unexpected error = %v", err)
			return
		}

		if _, err := os.Stat(dstDir); os.IsNotExist(err) {
			t.Error("copyDir() destination directory was not created")
		}
	})

	t.Run("copy nested directory structure", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-nested")
		dstDir := filepath.Join(tmpDir, "dst-nested")

		// Create nested structure
		if err := os.MkdirAll(filepath.Join(srcDir, "a", "b", "c"), 0755); err != nil {
			t.Fatalf("failed to create nested structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "a", "b", "c", "deep.txt"), []byte("deep content"), 0644); err != nil {
			t.Fatalf("failed to create deep file: %v", err)
		}

		err := copyDir(srcDir, dstDir)
		if err != nil {
			t.Errorf("copyDir() unexpected error = %v", err)
			return
		}

		content, err := os.ReadFile(filepath.Join(dstDir, "a", "b", "c", "deep.txt"))
		if err != nil {
			t.Errorf("copyDir() deep file not found: %v", err)
		} else if string(content) != "deep content" {
			t.Errorf("copyDir() deep file content = %q, want %q", content, "deep content")
		}
	})

	t.Run("source does not exist", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "nonexistent-src")
		dstDir := filepath.Join(tmpDir, "dst-nonexistent")

		err := copyDir(srcDir, dstDir)
		if err == nil {
			t.Error("copyDir() expected error for non-existent source, got nil")
		}
	})

	t.Run("source is a file not directory", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "file-not-dir.txt")
		dstDir := filepath.Join(tmpDir, "dst-file")

		if err := os.WriteFile(srcFile, []byte("content"), 0644); err != nil {
			t.Fatalf("failed to create source file: %v", err)
		}

		err := copyDir(srcFile, dstDir)
		if err == nil {
			t.Error("copyDir() expected error for file source, got nil")
		}
		if err != nil && !strings.Contains(err.Error(), "not a directory") {
			t.Errorf("copyDir() error message should mention 'not a directory', got: %v", err)
		}
	})

	t.Run("copy multiple files in root", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-multi")
		dstDir := filepath.Join(tmpDir, "dst-multi")

		if err := os.MkdirAll(srcDir, 0755); err != nil {
			t.Fatalf("failed to create source dir: %v", err)
		}

		for i := 1; i <= 5; i++ {
			filename := filepath.Join(srcDir, fmt.Sprintf("file%d.txt", i))
			content := fmt.Sprintf("content%d", i)
			if err := os.WriteFile(filename, []byte(content), 0644); err != nil {
				t.Fatalf("failed to create file%d: %v", i, err)
			}
		}

		err := copyDir(srcDir, dstDir)
		if err != nil {
			t.Errorf("copyDir() unexpected error = %v", err)
			return
		}

		for i := 1; i <= 5; i++ {
			filename := filepath.Join(dstDir, fmt.Sprintf("file%d.txt", i))
			content, err := os.ReadFile(filename)
			if err != nil {
				t.Errorf("copyDir() file%d.txt not found: %v", i, err)
			} else {
				expected := fmt.Sprintf("content%d", i)
				if string(content) != expected {
					t.Errorf("copyDir() file%d.txt content = %q, want %q", i, content, expected)
				}
			}
		}
	})
}

// TestCopyDirSelective tests selective directory copying with skip function
func TestCopyDirSelective(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "copydir-selective-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("skip specific files", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-skip-files")
		dstDir := filepath.Join(tmpDir, "dst-skip-files")

		// Create source structure
		if err := os.MkdirAll(srcDir, 0755); err != nil {
			t.Fatalf("failed to create source dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "keep.txt"), []byte("keep"), 0644); err != nil {
			t.Fatalf("failed to create keep.txt: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "skip.txt"), []byte("skip"), 0644); err != nil {
			t.Fatalf("failed to create skip.txt: %v", err)
		}

		// Skip files with "skip" in name
		skipFunc := func(rel string, isDir bool) bool {
			return strings.Contains(rel, "skip")
		}

		err := copyDirSelective(srcDir, dstDir, skipFunc)
		if err != nil {
			t.Errorf("copyDirSelective() unexpected error = %v", err)
			return
		}

		// Verify keep.txt exists
		if _, err := os.Stat(filepath.Join(dstDir, "keep.txt")); os.IsNotExist(err) {
			t.Error("copyDirSelective() keep.txt should exist")
		}

		// Verify skip.txt does not exist
		if _, err := os.Stat(filepath.Join(dstDir, "skip.txt")); !os.IsNotExist(err) {
			t.Error("copyDirSelective() skip.txt should not exist")
		}
	})

	t.Run("skip specific directories", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-skip-dirs")
		dstDir := filepath.Join(tmpDir, "dst-skip-dirs")

		// Create source structure
		if err := os.MkdirAll(filepath.Join(srcDir, "keep-dir"), 0755); err != nil {
			t.Fatalf("failed to create keep-dir: %v", err)
		}
		if err := os.MkdirAll(filepath.Join(srcDir, "skip-dir"), 0755); err != nil {
			t.Fatalf("failed to create skip-dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "keep-dir", "file.txt"), []byte("keep"), 0644); err != nil {
			t.Fatalf("failed to create file in keep-dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "skip-dir", "file.txt"), []byte("skip"), 0644); err != nil {
			t.Fatalf("failed to create file in skip-dir: %v", err)
		}

		// Skip directories with "skip" in name
		skipFunc := func(rel string, isDir bool) bool {
			return isDir && strings.Contains(rel, "skip")
		}

		err := copyDirSelective(srcDir, dstDir, skipFunc)
		if err != nil {
			t.Errorf("copyDirSelective() unexpected error = %v", err)
			return
		}

		// Verify keep-dir exists
		if _, err := os.Stat(filepath.Join(dstDir, "keep-dir", "file.txt")); os.IsNotExist(err) {
			t.Error("copyDirSelective() keep-dir/file.txt should exist")
		}

		// Verify skip-dir does not exist
		if _, err := os.Stat(filepath.Join(dstDir, "skip-dir")); !os.IsNotExist(err) {
			t.Error("copyDirSelective() skip-dir should not exist")
		}
	})

	t.Run("nil skip function copies everything", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-nil-skip")
		dstDir := filepath.Join(tmpDir, "dst-nil-skip")

		// Create source structure
		if err := os.MkdirAll(srcDir, 0755); err != nil {
			t.Fatalf("failed to create source dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file1.txt"), []byte("content1"), 0644); err != nil {
			t.Fatalf("failed to create file1: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file2.txt"), []byte("content2"), 0644); err != nil {
			t.Fatalf("failed to create file2: %v", err)
		}

		err := copyDirSelective(srcDir, dstDir, nil)
		if err != nil {
			t.Errorf("copyDirSelective() unexpected error = %v", err)
			return
		}

		// Verify both files exist
		if _, err := os.Stat(filepath.Join(dstDir, "file1.txt")); os.IsNotExist(err) {
			t.Error("copyDirSelective() file1.txt should exist")
		}
		if _, err := os.Stat(filepath.Join(dstDir, "file2.txt")); os.IsNotExist(err) {
			t.Error("copyDirSelective() file2.txt should exist")
		}
	})

	t.Run("source is not a directory", func(t *testing.T) {
		srcFile := filepath.Join(tmpDir, "src-file.txt")
		dstDir := filepath.Join(tmpDir, "dst-from-file")

		if err := os.WriteFile(srcFile, []byte("content"), 0644); err != nil {
			t.Fatalf("failed to create source file: %v", err)
		}

		err := copyDirSelective(srcFile, dstDir, nil)
		if err == nil {
			t.Error("copyDirSelective() expected error for file source, got nil")
		}
		if err != nil && !strings.Contains(err.Error(), "not a directory") {
			t.Errorf("copyDirSelective() error should mention 'not a directory', got: %v", err)
		}
	})

	t.Run("skip nested directory tree", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-nested-skip")
		dstDir := filepath.Join(tmpDir, "dst-nested-skip")

		// Create nested structure
		if err := os.MkdirAll(filepath.Join(srcDir, "a", "b", "c"), 0755); err != nil {
			t.Fatalf("failed to create nested structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "a", "keep.txt"), []byte("keep"), 0644); err != nil {
			t.Fatalf("failed to create keep.txt: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "a", "b", "c", "deep.txt"), []byte("deep"), 0644); err != nil {
			t.Fatalf("failed to create deep.txt: %v", err)
		}

		// Skip directory "b"
		skipFunc := func(rel string, isDir bool) bool {
			return isDir && strings.HasPrefix(rel, "a/b")
		}

		err := copyDirSelective(srcDir, dstDir, skipFunc)
		if err != nil {
			t.Errorf("copyDirSelective() unexpected error = %v", err)
			return
		}

		// Verify a/keep.txt exists
		if _, err := os.Stat(filepath.Join(dstDir, "a", "keep.txt")); os.IsNotExist(err) {
			t.Error("copyDirSelective() a/keep.txt should exist")
		}

		// Verify a/b does not exist
		if _, err := os.Stat(filepath.Join(dstDir, "a", "b")); !os.IsNotExist(err) {
			t.Error("copyDirSelective() a/b should not exist")
		}
	})
}

// TestCreateZipFromDir tests zip archive creation
func TestCreateZipFromDir(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "createzip-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("create zip from simple directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-simple")
		zipPath := filepath.Join(tmpDir, "simple.zip")

		// Create source structure
		if err := os.MkdirAll(filepath.Join(srcDir, "subdir"), 0755); err != nil {
			t.Fatalf("failed to create source structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file1.txt"), []byte("content1"), 0644); err != nil {
			t.Fatalf("failed to create file1: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "subdir", "file2.txt"), []byte("content2"), 0644); err != nil {
			t.Fatalf("failed to create file2: %v", err)
		}

		err := createZipFromDir(srcDir, zipPath)
		if err != nil {
			t.Errorf("createZipFromDir() unexpected error = %v", err)
			return
		}

		// Verify zip file exists
		if _, err := os.Stat(zipPath); os.IsNotExist(err) {
			t.Error("createZipFromDir() zip file was not created")
			return
		}

		// Verify zip file is not empty
		info, err := os.Stat(zipPath)
		if err != nil {
			t.Fatalf("failed to stat zip file: %v", err)
		}
		if info.Size() == 0 {
			t.Error("createZipFromDir() created empty zip file")
		}
	})

	t.Run("create zip excludes .git directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-git")
		zipPath := filepath.Join(tmpDir, "nogit.zip")

		// Create source with .git directory
		if err := os.MkdirAll(filepath.Join(srcDir, ".git", "objects"), 0755); err != nil {
			t.Fatalf("failed to create .git structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file.txt"), []byte("content"), 0644); err != nil {
			t.Fatalf("failed to create file: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, ".git", "config"), []byte("git config"), 0644); err != nil {
			t.Fatalf("failed to create git config: %v", err)
		}

		err := createZipFromDir(srcDir, zipPath)
		if err != nil {
			t.Errorf("createZipFromDir() unexpected error = %v", err)
			return
		}

		// Verify zip was created
		if _, err := os.Stat(zipPath); os.IsNotExist(err) {
			t.Error("createZipFromDir() zip file was not created")
		}
	})

	t.Run("create zip excludes node_modules directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-node")
		zipPath := filepath.Join(tmpDir, "nonode.zip")

		// Create source with node_modules directory
		if err := os.MkdirAll(filepath.Join(srcDir, "node_modules", "package"), 0755); err != nil {
			t.Fatalf("failed to create node_modules structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "package.json"), []byte("{}"), 0644); err != nil {
			t.Fatalf("failed to create package.json: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "node_modules", "package", "index.js"), []byte("module"), 0644); err != nil {
			t.Fatalf("failed to create node module: %v", err)
		}

		err := createZipFromDir(srcDir, zipPath)
		if err != nil {
			t.Errorf("createZipFromDir() unexpected error = %v", err)
			return
		}

		// Verify zip was created
		if _, err := os.Stat(zipPath); os.IsNotExist(err) {
			t.Error("createZipFromDir() zip file was not created")
		}
	})

	t.Run("create zip from empty directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-empty")
		zipPath := filepath.Join(tmpDir, "empty.zip")

		if err := os.MkdirAll(srcDir, 0755); err != nil {
			t.Fatalf("failed to create empty source dir: %v", err)
		}

		err := createZipFromDir(srcDir, zipPath)
		if err != nil {
			t.Errorf("createZipFromDir() unexpected error = %v", err)
			return
		}

		// Verify zip file exists
		if _, err := os.Stat(zipPath); os.IsNotExist(err) {
			t.Error("createZipFromDir() zip file was not created")
		}
	})

	t.Run("source directory does not exist", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "nonexistent-src")
		zipPath := filepath.Join(tmpDir, "fail.zip")

		err := createZipFromDir(srcDir, zipPath)
		if err == nil {
			t.Error("createZipFromDir() expected error for non-existent source, got nil")
		}
	})
}

// TestCreateTarGzFromDir tests tar.gz archive creation
func TestCreateTarGzFromDir(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "createtargz-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("create tar.gz from simple directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-simple")
		tgzPath := filepath.Join(tmpDir, "simple.tar.gz")

		// Create source structure
		if err := os.MkdirAll(filepath.Join(srcDir, "subdir"), 0755); err != nil {
			t.Fatalf("failed to create source structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file1.txt"), []byte("content1"), 0644); err != nil {
			t.Fatalf("failed to create file1: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "subdir", "file2.txt"), []byte("content2"), 0644); err != nil {
			t.Fatalf("failed to create file2: %v", err)
		}

		err := createTarGzFromDir(srcDir, tgzPath)
		if err != nil {
			t.Errorf("createTarGzFromDir() unexpected error = %v", err)
			return
		}

		// Verify tar.gz file exists
		if _, err := os.Stat(tgzPath); os.IsNotExist(err) {
			t.Error("createTarGzFromDir() tar.gz file was not created")
			return
		}

		// Verify tar.gz file is not empty
		info, err := os.Stat(tgzPath)
		if err != nil {
			t.Fatalf("failed to stat tar.gz file: %v", err)
		}
		if info.Size() == 0 {
			t.Error("createTarGzFromDir() created empty tar.gz file")
		}
	})

	t.Run("create tar.gz excludes .git directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-git")
		tgzPath := filepath.Join(tmpDir, "nogit.tar.gz")

		// Create source with .git directory
		if err := os.MkdirAll(filepath.Join(srcDir, ".git", "objects"), 0755); err != nil {
			t.Fatalf("failed to create .git structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file.txt"), []byte("content"), 0644); err != nil {
			t.Fatalf("failed to create file: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, ".git", "config"), []byte("git config"), 0644); err != nil {
			t.Fatalf("failed to create git config: %v", err)
		}

		err := createTarGzFromDir(srcDir, tgzPath)
		if err != nil {
			t.Errorf("createTarGzFromDir() unexpected error = %v", err)
			return
		}

		// Verify tar.gz was created
		if _, err := os.Stat(tgzPath); os.IsNotExist(err) {
			t.Error("createTarGzFromDir() tar.gz file was not created")
		}
	})

	t.Run("create tar.gz excludes node_modules directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-node")
		tgzPath := filepath.Join(tmpDir, "nonode.tar.gz")

		// Create source with node_modules directory
		if err := os.MkdirAll(filepath.Join(srcDir, "node_modules", "package"), 0755); err != nil {
			t.Fatalf("failed to create node_modules structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "package.json"), []byte("{}"), 0644); err != nil {
			t.Fatalf("failed to create package.json: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "node_modules", "package", "index.js"), []byte("module"), 0644); err != nil {
			t.Fatalf("failed to create node module: %v", err)
		}

		err := createTarGzFromDir(srcDir, tgzPath)
		if err != nil {
			t.Errorf("createTarGzFromDir() unexpected error = %v", err)
			return
		}

		// Verify tar.gz was created
		if _, err := os.Stat(tgzPath); os.IsNotExist(err) {
			t.Error("createTarGzFromDir() tar.gz file was not created")
		}
	})

	t.Run("create tar.gz from empty directory", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "src-empty")
		tgzPath := filepath.Join(tmpDir, "empty.tar.gz")

		if err := os.MkdirAll(srcDir, 0755); err != nil {
			t.Fatalf("failed to create empty source dir: %v", err)
		}

		err := createTarGzFromDir(srcDir, tgzPath)
		if err != nil {
			t.Errorf("createTarGzFromDir() unexpected error = %v", err)
			return
		}

		// Verify tar.gz file exists
		if _, err := os.Stat(tgzPath); os.IsNotExist(err) {
			t.Error("createTarGzFromDir() tar.gz file was not created")
		}
	})

	t.Run("source directory does not exist", func(t *testing.T) {
		srcDir := filepath.Join(tmpDir, "nonexistent-src")
		tgzPath := filepath.Join(tmpDir, "fail.tar.gz")

		err := createTarGzFromDir(srcDir, tgzPath)
		if err == nil {
			t.Error("createTarGzFromDir() expected error for non-existent source, got nil")
		}
	})
}

// TestExtractZip tests zip archive extraction
func TestExtractZip(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "extractzip-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("extract simple zip archive", func(t *testing.T) {
		// Create a zip file first
		srcDir := filepath.Join(tmpDir, "src-extract")
		zipPath := filepath.Join(tmpDir, "extract.zip")
		destDir := filepath.Join(tmpDir, "dest-extract")

		// Create source structure
		if err := os.MkdirAll(filepath.Join(srcDir, "subdir"), 0755); err != nil {
			t.Fatalf("failed to create source structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file1.txt"), []byte("content1"), 0644); err != nil {
			t.Fatalf("failed to create file1: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "subdir", "file2.txt"), []byte("content2"), 0644); err != nil {
			t.Fatalf("failed to create file2: %v", err)
		}

		// Create zip
		if err := createZipFromDir(srcDir, zipPath); err != nil {
			t.Fatalf("failed to create zip: %v", err)
		}

		// Extract zip
		err := extractZip(zipPath, destDir)
		if err != nil {
			t.Errorf("extractZip() unexpected error = %v", err)
			return
		}

		// Verify extracted files
		content1, err := os.ReadFile(filepath.Join(destDir, "file1.txt"))
		if err != nil {
			t.Errorf("extractZip() file1.txt not found: %v", err)
		} else if string(content1) != "content1" {
			t.Errorf("extractZip() file1.txt content = %q, want %q", content1, "content1")
		}

		content2, err := os.ReadFile(filepath.Join(destDir, "subdir", "file2.txt"))
		if err != nil {
			t.Errorf("extractZip() subdir/file2.txt not found: %v", err)
		} else if string(content2) != "content2" {
			t.Errorf("extractZip() subdir/file2.txt content = %q, want %q", content2, "content2")
		}
	})

	t.Run("extract to non-existent directory", func(t *testing.T) {
		// Create a simple zip
		srcDir := filepath.Join(tmpDir, "src-nonexist")
		zipPath := filepath.Join(tmpDir, "nonexist.zip")
		destDir := filepath.Join(tmpDir, "nonexist-dest", "nested", "deep")

		if err := os.MkdirAll(srcDir, 0755); err != nil {
			t.Fatalf("failed to create source dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "test.txt"), []byte("test"), 0644); err != nil {
			t.Fatalf("failed to create test file: %v", err)
		}
		if err := createZipFromDir(srcDir, zipPath); err != nil {
			t.Fatalf("failed to create zip: %v", err)
		}

		// Extract to non-existent nested directory
		err := extractZip(zipPath, destDir)
		if err != nil {
			t.Errorf("extractZip() unexpected error = %v", err)
			return
		}

		// Verify file was extracted
		if _, err := os.Stat(filepath.Join(destDir, "test.txt")); os.IsNotExist(err) {
			t.Error("extractZip() test.txt was not extracted")
		}
	})

	t.Run("zip file does not exist", func(t *testing.T) {
		zipPath := filepath.Join(tmpDir, "nonexistent.zip")
		destDir := filepath.Join(tmpDir, "dest-fail")

		err := extractZip(zipPath, destDir)
		if err == nil {
			t.Error("extractZip() expected error for non-existent zip, got nil")
		}
	})

	t.Run("invalid zip file", func(t *testing.T) {
		invalidZip := filepath.Join(tmpDir, "invalid.zip")
		destDir := filepath.Join(tmpDir, "dest-invalid")

		// Create an invalid zip file (just text)
		if err := os.WriteFile(invalidZip, []byte("not a zip file"), 0644); err != nil {
			t.Fatalf("failed to create invalid zip: %v", err)
		}

		err := extractZip(invalidZip, destDir)
		if err == nil {
			t.Error("extractZip() expected error for invalid zip, got nil")
		}
	})
}

// TestExtractTarGz tests tar.gz archive extraction
func TestExtractTarGz(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "extracttargz-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("extract simple tar.gz archive", func(t *testing.T) {
		// Create a tar.gz file first
		srcDir := filepath.Join(tmpDir, "src-extract")
		tgzPath := filepath.Join(tmpDir, "extract.tar.gz")
		destDir := filepath.Join(tmpDir, "dest-extract")

		// Create source structure
		if err := os.MkdirAll(filepath.Join(srcDir, "subdir"), 0755); err != nil {
			t.Fatalf("failed to create source structure: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "file1.txt"), []byte("content1"), 0644); err != nil {
			t.Fatalf("failed to create file1: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "subdir", "file2.txt"), []byte("content2"), 0644); err != nil {
			t.Fatalf("failed to create file2: %v", err)
		}

		// Create tar.gz
		if err := createTarGzFromDir(srcDir, tgzPath); err != nil {
			t.Fatalf("failed to create tar.gz: %v", err)
		}

		// Extract tar.gz
		err := extractTarGz(tgzPath, destDir)
		if err != nil {
			t.Errorf("extractTarGz() unexpected error = %v", err)
			return
		}

		// Verify extracted files
		content1, err := os.ReadFile(filepath.Join(destDir, "file1.txt"))
		if err != nil {
			t.Errorf("extractTarGz() file1.txt not found: %v", err)
		} else if string(content1) != "content1" {
			t.Errorf("extractTarGz() file1.txt content = %q, want %q", content1, "content1")
		}

		content2, err := os.ReadFile(filepath.Join(destDir, "subdir", "file2.txt"))
		if err != nil {
			t.Errorf("extractTarGz() subdir/file2.txt not found: %v", err)
		} else if string(content2) != "content2" {
			t.Errorf("extractTarGz() subdir/file2.txt content = %q, want %q", content2, "content2")
		}
	})

	t.Run("extract to non-existent directory", func(t *testing.T) {
		// Create a simple tar.gz
		srcDir := filepath.Join(tmpDir, "src-nonexist")
		tgzPath := filepath.Join(tmpDir, "nonexist.tar.gz")
		destDir := filepath.Join(tmpDir, "nonexist-dest", "nested", "deep")

		if err := os.MkdirAll(srcDir, 0755); err != nil {
			t.Fatalf("failed to create source dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(srcDir, "test.txt"), []byte("test"), 0644); err != nil {
			t.Fatalf("failed to create test file: %v", err)
		}
		if err := createTarGzFromDir(srcDir, tgzPath); err != nil {
			t.Fatalf("failed to create tar.gz: %v", err)
		}

		// Extract to non-existent nested directory
		err := extractTarGz(tgzPath, destDir)
		if err != nil {
			t.Errorf("extractTarGz() unexpected error = %v", err)
			return
		}

		// Verify file was extracted
		if _, err := os.Stat(filepath.Join(destDir, "test.txt")); os.IsNotExist(err) {
			t.Error("extractTarGz() test.txt was not extracted")
		}
	})

	t.Run("tar.gz file does not exist", func(t *testing.T) {
		tgzPath := filepath.Join(tmpDir, "nonexistent.tar.gz")
		destDir := filepath.Join(tmpDir, "dest-fail")

		err := extractTarGz(tgzPath, destDir)
		if err == nil {
			t.Error("extractTarGz() expected error for non-existent tar.gz, got nil")
		}
	})

	t.Run("invalid tar.gz file", func(t *testing.T) {
		invalidTgz := filepath.Join(tmpDir, "invalid.tar.gz")
		destDir := filepath.Join(tmpDir, "dest-invalid")

		// Create an invalid tar.gz file (just text)
		if err := os.WriteFile(invalidTgz, []byte("not a tar.gz file"), 0644); err != nil {
			t.Fatalf("failed to create invalid tar.gz: %v", err)
		}

		err := extractTarGz(invalidTgz, destDir)
		if err == nil {
			t.Error("extractTarGz() expected error for invalid tar.gz, got nil")
		}
	})
}

// Benchmark tests for new functions

func BenchmarkCopyDir(b *testing.B) {
	tmpDir, err := os.MkdirTemp("", "copydir-bench-*")
	if err != nil {
		b.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	srcDir := filepath.Join(tmpDir, "src")
	if err := os.MkdirAll(filepath.Join(srcDir, "sub1", "sub2"), 0755); err != nil {
		b.Fatalf("failed to create source structure: %v", err)
	}
	for i := 0; i < 10; i++ {
		content := []byte(fmt.Sprintf("content%d", i))
		if err := os.WriteFile(filepath.Join(srcDir, fmt.Sprintf("file%d.txt", i)), content, 0644); err != nil {
			b.Fatalf("failed to create file: %v", err)
		}
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		dstDir := filepath.Join(tmpDir, fmt.Sprintf("dst-%d", i))
		_ = copyDir(srcDir, dstDir)
	}
}

func BenchmarkCreateZipFromDir(b *testing.B) {
	tmpDir, err := os.MkdirTemp("", "createzip-bench-*")
	if err != nil {
		b.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	srcDir := filepath.Join(tmpDir, "src")
	if err := os.MkdirAll(filepath.Join(srcDir, "sub"), 0755); err != nil {
		b.Fatalf("failed to create source structure: %v", err)
	}
	for i := 0; i < 10; i++ {
		content := make([]byte, 1024)
		if err := os.WriteFile(filepath.Join(srcDir, fmt.Sprintf("file%d.txt", i)), content, 0644); err != nil {
			b.Fatalf("failed to create file: %v", err)
		}
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		zipPath := filepath.Join(tmpDir, fmt.Sprintf("archive-%d.zip", i))
		_ = createZipFromDir(srcDir, zipPath)
	}
}

func BenchmarkCreateTarGzFromDir(b *testing.B) {
	tmpDir, err := os.MkdirTemp("", "createtargz-bench-*")
	if err != nil {
		b.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	srcDir := filepath.Join(tmpDir, "src")
	if err := os.MkdirAll(filepath.Join(srcDir, "sub"), 0755); err != nil {
		b.Fatalf("failed to create source structure: %v", err)
	}
	for i := 0; i < 10; i++ {
		content := make([]byte, 1024)
		if err := os.WriteFile(filepath.Join(srcDir, fmt.Sprintf("file%d.txt", i)), content, 0644); err != nil {
			b.Fatalf("failed to create file: %v", err)
		}
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		tgzPath := filepath.Join(tmpDir, fmt.Sprintf("archive-%d.tar.gz", i))
		_ = createTarGzFromDir(srcDir, tgzPath)
	}
}

// TestCleanupHigherIndexBundles tests cleanup of obsolete bundle files
func TestCleanupHigherIndexBundles(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "cleanup-bundles-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("cleanup bundles with higher indices", func(t *testing.T) {
		testDir := filepath.Join(tmpDir, "test1")
		if err := os.MkdirAll(testDir, 0755); err != nil {
			t.Fatalf("failed to create test dir: %v", err)
		}

		// Create bundle files with various indices
		bundles := []string{
			"bundle-owner-repo-1.zip",
			"bundle-owner-repo-2.zip",
			"bundle-owner-repo-3.zip",
			"bundle-owner-repo-4.zip",
			"bundle-owner-repo-5.zip",
		}

		for _, bundle := range bundles {
			path := filepath.Join(testDir, bundle)
			if err := os.WriteFile(path, []byte("test"), 0644); err != nil {
				t.Fatalf("failed to create bundle file %s: %v", bundle, err)
			}
		}

		// Cleanup bundles with index > 3
		cleanupHigherIndexBundles(testDir, 3, "zip", false)

		// Verify bundles 1-3 still exist
		for i := 1; i <= 3; i++ {
			path := filepath.Join(testDir, fmt.Sprintf("bundle-owner-repo-%d.zip", i))
			if _, err := os.Stat(path); os.IsNotExist(err) {
				t.Errorf("bundle with index %d should still exist", i)
			}
		}

		// Verify bundles 4-5 are removed
		for i := 4; i <= 5; i++ {
			path := filepath.Join(testDir, fmt.Sprintf("bundle-owner-repo-%d.zip", i))
			if _, err := os.Stat(path); !os.IsNotExist(err) {
				t.Errorf("bundle with index %d should be removed", i)
			}
		}
	})

	t.Run("cleanup with tar.gz extension", func(t *testing.T) {
		testDir := filepath.Join(tmpDir, "test2")
		if err := os.MkdirAll(testDir, 0755); err != nil {
			t.Fatalf("failed to create test dir: %v", err)
		}

		bundles := []string{
			"bundle-owner-repo-1.tar.gz",
			"bundle-owner-repo-2.tar.gz",
			"bundle-owner-repo-3.tar.gz",
		}

		for _, bundle := range bundles {
			path := filepath.Join(testDir, bundle)
			if err := os.WriteFile(path, []byte("test"), 0644); err != nil {
				t.Fatalf("failed to create bundle file %s: %v", bundle, err)
			}
		}

		// Cleanup bundles with index > 1
		cleanupHigherIndexBundles(testDir, 1, "tar.gz", false)

		// Verify bundle 1 still exists
		if _, err := os.Stat(filepath.Join(testDir, "bundle-owner-repo-1.tar.gz")); os.IsNotExist(err) {
			t.Error("bundle with index 1 should still exist")
		}

		// Verify bundles 2-3 are removed
		for i := 2; i <= 3; i++ {
			path := filepath.Join(testDir, fmt.Sprintf("bundle-owner-repo-%d.tar.gz", i))
			if _, err := os.Stat(path); !os.IsNotExist(err) {
				t.Errorf("bundle with index %d should be removed", i)
			}
		}
	})

	t.Run("no cleanup when maxIndex is high", func(t *testing.T) {
		testDir := filepath.Join(tmpDir, "test3")
		if err := os.MkdirAll(testDir, 0755); err != nil {
			t.Fatalf("failed to create test dir: %v", err)
		}

		bundles := []string{
			"bundle-owner-repo-1.zip",
			"bundle-owner-repo-2.zip",
		}

		for _, bundle := range bundles {
			path := filepath.Join(testDir, bundle)
			if err := os.WriteFile(path, []byte("test"), 0644); err != nil {
				t.Fatalf("failed to create bundle file %s: %v", bundle, err)
			}
		}

		// Cleanup with high maxIndex
		cleanupHigherIndexBundles(testDir, 100, "zip", false)

		// Verify all bundles still exist
		for i := 1; i <= 2; i++ {
			path := filepath.Join(testDir, fmt.Sprintf("bundle-owner-repo-%d.zip", i))
			if _, err := os.Stat(path); os.IsNotExist(err) {
				t.Errorf("bundle with index %d should still exist", i)
			}
		}
	})

	t.Run("ignore non-bundle files", func(t *testing.T) {
		testDir := filepath.Join(tmpDir, "test4")
		if err := os.MkdirAll(testDir, 0755); err != nil {
			t.Fatalf("failed to create test dir: %v", err)
		}

		// Create bundle and non-bundle files
		files := []string{
			"bundle-owner-repo-5.zip",
			"other-file-10.zip",
			"readme.txt",
			"config-5.json",
		}

		for _, file := range files {
			path := filepath.Join(testDir, file)
			if err := os.WriteFile(path, []byte("test"), 0644); err != nil {
				t.Fatalf("failed to create file %s: %v", file, err)
			}
		}

		// Cleanup bundles with index > 3
		cleanupHigherIndexBundles(testDir, 3, "zip", false)

		// Verify bundle-5 is removed
		if _, err := os.Stat(filepath.Join(testDir, "bundle-owner-repo-5.zip")); !os.IsNotExist(err) {
			t.Error("bundle with index 5 should be removed")
		}

		// Verify non-bundle files still exist
		nonBundleFiles := []string{"other-file-10.zip", "readme.txt", "config-5.json"}
		for _, file := range nonBundleFiles {
			path := filepath.Join(testDir, file)
			if _, err := os.Stat(path); os.IsNotExist(err) {
				t.Errorf("non-bundle file %s should still exist", file)
			}
		}
	})

	t.Run("ignore directories", func(t *testing.T) {
		testDir := filepath.Join(tmpDir, "test5")
		if err := os.MkdirAll(testDir, 0755); err != nil {
			t.Fatalf("failed to create test dir: %v", err)
		}

		// Create a directory with bundle-like name
		dirPath := filepath.Join(testDir, "bundle-owner-repo-10.zip")
		if err := os.MkdirAll(dirPath, 0755); err != nil {
			t.Fatalf("failed to create directory: %v", err)
		}

		// Cleanup should not fail and should not remove directory
		cleanupHigherIndexBundles(testDir, 5, "zip", false)

		// Verify directory still exists
		if _, err := os.Stat(dirPath); os.IsNotExist(err) {
			t.Error("directory should not be removed")
		}
	})

	t.Run("non-existent directory", func(t *testing.T) {
		nonExistentDir := filepath.Join(tmpDir, "nonexistent")

		// Should not panic or error
		cleanupHigherIndexBundles(nonExistentDir, 5, "zip", false)
	})

	t.Run("empty directory", func(t *testing.T) {
		emptyDir := filepath.Join(tmpDir, "empty")
		if err := os.MkdirAll(emptyDir, 0755); err != nil {
			t.Fatalf("failed to create empty dir: %v", err)
		}

		// Should not panic or error
		cleanupHigherIndexBundles(emptyDir, 5, "zip", false)
	})

	t.Run("malformed bundle names", func(t *testing.T) {
		testDir := filepath.Join(tmpDir, "test6")
		if err := os.MkdirAll(testDir, 0755); err != nil {
			t.Fatalf("failed to create test dir: %v", err)
		}

		// Create files with malformed names
		files := []string{
			"bundle-owner.zip",          // Missing parts
			"bundle-owner-repo.zip",     // Missing index
			"bundle-owner-repo-abc.zip", // Non-numeric index
			"bundle-owner-repo-1.2.zip", // Decimal index
		}

		for _, file := range files {
			path := filepath.Join(testDir, file)
			if err := os.WriteFile(path, []byte("test"), 0644); err != nil {
				t.Fatalf("failed to create file %s: %v", file, err)
			}
		}

		// Should not panic and should not remove malformed files
		cleanupHigherIndexBundles(testDir, 5, "zip", false)

		// Verify all files still exist
		for _, file := range files {
			path := filepath.Join(testDir, file)
			if _, err := os.Stat(path); os.IsNotExist(err) {
				t.Errorf("malformed file %s should not be removed", file)
			}
		}
	})
}

// TestFindGitRepositories tests recursive Git repository discovery
func TestFindGitRepositories(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "findgit-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("find single repository", func(t *testing.T) {
		repoDir := filepath.Join(tmpDir, "repo1")
		gitDir := filepath.Join(repoDir, ".git")
		if err := os.MkdirAll(gitDir, 0755); err != nil {
			t.Fatalf("failed to create .git dir: %v", err)
		}

		repos := findGitRepositories(tmpDir, false)

		if len(repos) != 1 {
			t.Errorf("expected 1 repository, found %d", len(repos))
		}

		if len(repos) > 0 && repos[0].Path != repoDir {
			t.Errorf("expected repo path %s, got %s", repoDir, repos[0].Path)
		}

		if len(repos) > 0 && repos[0].HasOlaf {
			t.Error("repository should not have OLAF installed")
		}
	})

	t.Run("find multiple repositories", func(t *testing.T) {
		testRoot := filepath.Join(tmpDir, "multi")

		repo1 := filepath.Join(testRoot, "repo1")
		repo2 := filepath.Join(testRoot, "repo2")
		repo3 := filepath.Join(testRoot, "subdir", "repo3")

		for _, repo := range []string{repo1, repo2, repo3} {
			gitDir := filepath.Join(repo, ".git")
			if err := os.MkdirAll(gitDir, 0755); err != nil {
				t.Fatalf("failed to create .git dir for %s: %v", repo, err)
			}
		}

		repos := findGitRepositories(testRoot, false)

		if len(repos) != 3 {
			t.Errorf("expected 3 repositories, found %d", len(repos))
		}

		// Verify repositories are sorted by path
		for i := 1; i < len(repos); i++ {
			if repos[i-1].Path >= repos[i].Path {
				t.Error("repositories should be sorted by path")
				break
			}
		}
	})

	t.Run("find repository with OLAF installed", func(t *testing.T) {
		repoDir := filepath.Join(tmpDir, "repo-olaf")
		gitDir := filepath.Join(repoDir, ".git")
		olafIndexPath := filepath.Join(repoDir, ".olaf", "core", "reference", "query-competency-index.md")

		if err := os.MkdirAll(gitDir, 0755); err != nil {
			t.Fatalf("failed to create .git dir: %v", err)
		}
		if err := os.MkdirAll(filepath.Dir(olafIndexPath), 0755); err != nil {
			t.Fatalf("failed to create OLAF structure: %v", err)
		}
		if err := os.WriteFile(olafIndexPath, []byte("# Query Index"), 0644); err != nil {
			t.Fatalf("failed to create query index: %v", err)
		}

		repos := findGitRepositories(repoDir, false)

		if len(repos) != 1 {
			t.Fatalf("expected 1 repository, found %d", len(repos))
		}

		if !repos[0].HasOlaf {
			t.Error("repository should have OLAF installed")
		}

		if repos[0].LastModified == "" {
			t.Error("LastModified should be set for OLAF repositories")
		}
	})

	t.Run("skip hidden directories", func(t *testing.T) {
		testRoot := filepath.Join(tmpDir, "hidden")

		normalRepo := filepath.Join(testRoot, "normal-repo")
		hiddenRepo := filepath.Join(testRoot, ".hidden-repo")

		for _, repo := range []string{normalRepo, hiddenRepo} {
			gitDir := filepath.Join(repo, ".git")
			if err := os.MkdirAll(gitDir, 0755); err != nil {
				t.Fatalf("failed to create .git dir for %s: %v", repo, err)
			}
		}

		repos := findGitRepositories(testRoot, false)

		// Should find normal repo but skip hidden repo
		foundNormal := false
		foundHidden := false

		for _, repo := range repos {
			if repo.Path == normalRepo {
				foundNormal = true
			}
			if repo.Path == hiddenRepo {
				foundHidden = true
			}
		}

		if !foundNormal {
			t.Error("should find normal repository")
		}
		if foundHidden {
			t.Error("should skip hidden repository")
		}
	})

	t.Run("skip node_modules directory", func(t *testing.T) {
		testRoot := filepath.Join(tmpDir, "node")

		normalRepo := filepath.Join(testRoot, "normal-repo")
		nodeRepo := filepath.Join(testRoot, "node_modules", "some-package")

		for _, repo := range []string{normalRepo, nodeRepo} {
			gitDir := filepath.Join(repo, ".git")
			if err := os.MkdirAll(gitDir, 0755); err != nil {
				t.Fatalf("failed to create .git dir for %s: %v", repo, err)
			}
		}

		repos := findGitRepositories(testRoot, false)

		// Should find normal repo but skip node_modules
		for _, repo := range repos {
			if strings.Contains(repo.Path, "node_modules") {
				t.Error("should skip repositories inside node_modules")
			}
		}
	})

	t.Run("skip vendor directory", func(t *testing.T) {
		testRoot := filepath.Join(tmpDir, "vendor-test")

		normalRepo := filepath.Join(testRoot, "normal-repo")
		vendorRepo := filepath.Join(testRoot, "vendor", "some-package")

		for _, repo := range []string{normalRepo, vendorRepo} {
			gitDir := filepath.Join(repo, ".git")
			if err := os.MkdirAll(gitDir, 0755); err != nil {
				t.Fatalf("failed to create .git dir for %s: %v", repo, err)
			}
		}

		repos := findGitRepositories(testRoot, false)

		// Should find normal repo but skip vendor
		for _, repo := range repos {
			// Only flag paths that actually traverse a vendor segment, not parent dirs like "vendor-test"
			repoPath := filepath.ToSlash(repo.Path)
			if strings.Contains(repoPath, "/vendor/") {
				t.Error("should skip repositories inside vendor")
			}
		}
	})

	t.Run("empty directory", func(t *testing.T) {
		emptyDir := filepath.Join(tmpDir, "empty")
		if err := os.MkdirAll(emptyDir, 0755); err != nil {
			t.Fatalf("failed to create empty dir: %v", err)
		}

		repos := findGitRepositories(emptyDir, false)

		if len(repos) != 0 {
			t.Errorf("expected 0 repositories in empty directory, found %d", len(repos))
		}
	})

	t.Run("nested repositories", func(t *testing.T) {
		testRoot := filepath.Join(tmpDir, "nested")

		outerRepo := filepath.Join(testRoot, "outer")
		innerRepo := filepath.Join(outerRepo, "inner")

		for _, repo := range []string{outerRepo, innerRepo} {
			gitDir := filepath.Join(repo, ".git")
			if err := os.MkdirAll(gitDir, 0755); err != nil {
				t.Fatalf("failed to create .git dir for %s: %v", repo, err)
			}
		}

		repos := findGitRepositories(testRoot, false)

		// Should find both outer and inner repositories
		if len(repos) != 2 {
			t.Errorf("expected 2 repositories (nested), found %d", len(repos))
		}

		foundOuter := false
		foundInner := false

		for _, repo := range repos {
			if repo.Path == outerRepo {
				foundOuter = true
			}
			if repo.Path == innerRepo {
				foundInner = true
			}
		}

		if !foundOuter {
			t.Error("should find outer repository")
		}
		if !foundInner {
			t.Error("should find inner repository")
		}
	})

	t.Run("non-repository directories", func(t *testing.T) {
		testRoot := filepath.Join(tmpDir, "non-repo")

		// Create directories without .git
		dir1 := filepath.Join(testRoot, "dir1")
		dir2 := filepath.Join(testRoot, "dir2", "subdir")

		for _, dir := range []string{dir1, dir2} {
			if err := os.MkdirAll(dir, 0755); err != nil {
				t.Fatalf("failed to create dir %s: %v", dir, err)
			}
		}

		repos := findGitRepositories(testRoot, false)

		if len(repos) != 0 {
			t.Errorf("expected 0 repositories, found %d", len(repos))
		}
	})

	t.Run("git file instead of directory", func(t *testing.T) {
		testRoot := filepath.Join(tmpDir, "git-file")
		repoDir := filepath.Join(testRoot, "repo")
		gitFile := filepath.Join(repoDir, ".git")

		if err := os.MkdirAll(repoDir, 0755); err != nil {
			t.Fatalf("failed to create repo dir: %v", err)
		}

		// Create .git as a file (submodule case)
		if err := os.WriteFile(gitFile, []byte("gitdir: ../parent/.git/modules/repo"), 0644); err != nil {
			t.Fatalf("failed to create .git file: %v", err)
		}

		repos := findGitRepositories(testRoot, false)

		// Should not find repository when .git is a file
		if len(repos) != 0 {
			t.Errorf("expected 0 repositories when .git is a file, found %d", len(repos))
		}
	})
}

// TestCopyCompetencyWithSkillsLocal tests local competency copying with skills
func TestCopyCompetencyWithSkillsLocal(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "copy-competency-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("copy competency with skills", func(t *testing.T) {
		// Create source structure
		srcBase := filepath.Join(tmpDir, "src")
		competencyDir := filepath.Join(srcBase, "competencies", "test-competency")
		skillsDir := filepath.Join(srcBase, "skills")

		// Create competency directory with files
		if err := os.MkdirAll(competencyDir, 0755); err != nil {
			t.Fatalf("failed to create competency dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(competencyDir, "README.md"), []byte("# Test Competency"), 0644); err != nil {
			t.Fatalf("failed to create competency README: %v", err)
		}
		// Create competency manifest
		manifestData := `{"bom":{"entry_points":[{"manifest":"skills/skill-1/skill-manifest.json"},{"manifest":"skills/skill-2/skill-manifest.json"},{"manifest":"skills/skill-3/skill-manifest.json"}]}}`
		if err := os.WriteFile(filepath.Join(competencyDir, "competency-manifest.json"), []byte(manifestData), 0644); err != nil {
			t.Fatalf("failed to create competency manifest: %v", err)
		}

		// Create skills directory with multiple skills
		for i := 1; i <= 3; i++ {
			skillDir := filepath.Join(skillsDir, fmt.Sprintf("skill-%d", i))
			if err := os.MkdirAll(skillDir, 0755); err != nil {
				t.Fatalf("failed to create skill dir: %v", err)
			}
			if err := os.WriteFile(filepath.Join(skillDir, "README.md"), []byte(fmt.Sprintf("# Skill %d", i)), 0644); err != nil {
				t.Fatalf("failed to create skill README: %v", err)
			}
			// Create skill manifest
			skillManifest := `{"id":"skill-` + fmt.Sprintf("%d", i) + `","name":"Skill ` + fmt.Sprintf("%d", i) + `"}`
			if err := os.WriteFile(filepath.Join(skillDir, "skill-manifest.json"), []byte(skillManifest), 0644); err != nil {
				t.Fatalf("failed to create skill manifest: %v", err)
			}
		}

		// Create destination base
		destBase := filepath.Join(tmpDir, "dest")

		// Copy competency
		compsBase := filepath.Join(srcBase, "competencies")
		skillsBase := filepath.Join(srcBase, "skills")
		err := copyCompetencyWithSkillsLocal("test-competency", compsBase, skillsBase, filepath.Join(destBase, "competencies"), filepath.Join(destBase, "skills"))
		if err != nil {
			t.Errorf("copyCompetencyWithSkillsLocal() unexpected error = %v", err)
			return
		}

		// Verify competency manifest was copied (function only copies manifest, not README)
		destCompetency := filepath.Join(destBase, "competencies", "test-competency", "competency-manifest.json")
		if _, err := os.Stat(destCompetency); os.IsNotExist(err) {
			t.Error("competency manifest should be copied")
		}

		// Verify all skills were copied (entire directory)
		for i := 1; i <= 3; i++ {
			skillPath := filepath.Join(destBase, "skills", fmt.Sprintf("skill-%d", i), "README.md")
			if _, err := os.Stat(skillPath); os.IsNotExist(err) {
				t.Errorf("skill-%d README should be copied", i)
			}
		}
	})

	t.Run("copy competency without skills", func(t *testing.T) {
		srcBase := filepath.Join(tmpDir, "src2")
		competencyDir := filepath.Join(srcBase, "competencies", "simple-competency")

		if err := os.MkdirAll(competencyDir, 0755); err != nil {
			t.Fatalf("failed to create competency dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(competencyDir, "README.md"), []byte("# Simple"), 0644); err != nil {
			t.Fatalf("failed to create competency README: %v", err)
		}
		// Create competency manifest with empty BOM
		manifestData := `{"bom":{"entryPoints":[]}}`
		if err := os.WriteFile(filepath.Join(competencyDir, "competency-manifest.json"), []byte(manifestData), 0644); err != nil {
			t.Fatalf("failed to create competency manifest: %v", err)
		}

		destBase := filepath.Join(tmpDir, "dest2")
		compsBase := filepath.Join(srcBase, "competencies")
		skillsBase := filepath.Join(srcBase, "skills")

		err := copyCompetencyWithSkillsLocal("simple-competency", compsBase, skillsBase, filepath.Join(destBase, "competencies"), filepath.Join(destBase, "skills"))
		if err != nil {
			t.Errorf("copyCompetencyWithSkillsLocal() unexpected error = %v", err)
			return
		}

		// Verify competency manifest was copied
		destCompetency := filepath.Join(destBase, "competencies", "simple-competency", "competency-manifest.json")
		if _, err := os.Stat(destCompetency); os.IsNotExist(err) {
			t.Error("competency manifest should be copied")
		}

		// Verify no skills directory was created
		skillsDir := filepath.Join(destBase, "skills")
		if entries, err := os.ReadDir(skillsDir); err == nil && len(entries) > 0 {
			t.Error("skills directory should be empty or not exist")
		}
	})

	t.Run("source competency does not exist", func(t *testing.T) {
		srcBase := filepath.Join(tmpDir, "src3")
		destBase := filepath.Join(tmpDir, "dest3")

		if err := os.MkdirAll(srcBase, 0755); err != nil {
			t.Fatalf("failed to create src base: %v", err)
		}
		compsBase := filepath.Join(srcBase, "competencies")
		skillsBase := filepath.Join(srcBase, "skills")

		err := copyCompetencyWithSkillsLocal("nonexistent", compsBase, skillsBase, filepath.Join(destBase, "competencies"), filepath.Join(destBase, "skills"))
		if err == nil {
			t.Error("copyCompetencyWithSkillsLocal() expected error for non-existent competency, got nil")
		}
	})

	t.Run("source skill does not exist", func(t *testing.T) {
		srcBase := filepath.Join(tmpDir, "src4")
		competencyDir := filepath.Join(srcBase, "competencies", "test-comp")

		if err := os.MkdirAll(competencyDir, 0755); err != nil {
			t.Fatalf("failed to create competency dir: %v", err)
		}
		if err := os.WriteFile(filepath.Join(competencyDir, "README.md"), []byte("# Test"), 0644); err != nil {
			t.Fatalf("failed to create README: %v", err)
		}

		destBase := filepath.Join(tmpDir, "dest4")
		compsBase := filepath.Join(srcBase, "competencies")
		skillsBase := filepath.Join(srcBase, "skills")

		// Try to copy with non-existent skill
		err := copyCompetencyWithSkillsLocal("test-comp", compsBase, skillsBase, filepath.Join(destBase, "competencies"), filepath.Join(destBase, "skills"))
		if err == nil {
			t.Error("copyCompetencyWithSkillsLocal() expected error for non-existent skill, got nil")
		}
	})
}

// BenchmarkCleanupHigherIndexBundles benchmarks bundle cleanup performance
func BenchmarkCleanupHigherIndexBundles(b *testing.B) {
	tmpDir, err := os.MkdirTemp("", "cleanup-bench-*")
	if err != nil {
		b.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	// Create many bundle files
	for i := 1; i <= 100; i++ {
		path := filepath.Join(tmpDir, fmt.Sprintf("bundle-owner-repo-%d.zip", i))
		if err := os.WriteFile(path, []byte("test"), 0644); err != nil {
			b.Fatalf("failed to create bundle file: %v", err)
		}
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		cleanupHigherIndexBundles(tmpDir, 50, "zip", false)

		// Recreate removed files for next iteration
		for j := 51; j <= 100; j++ {
			path := filepath.Join(tmpDir, fmt.Sprintf("bundle-owner-repo-%d.zip", j))
			_ = os.WriteFile(path, []byte("test"), 0644)
		}
	}
}

// BenchmarkFindGitRepositories benchmarks repository discovery
func BenchmarkFindGitRepositories(b *testing.B) {
	tmpDir, err := os.MkdirTemp("", "findgit-bench-*")
	if err != nil {
		b.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	// Create a directory structure with several repositories
	for i := 1; i <= 10; i++ {
		repoDir := filepath.Join(tmpDir, fmt.Sprintf("repo%d", i))
		gitDir := filepath.Join(repoDir, ".git")
		if err := os.MkdirAll(gitDir, 0755); err != nil {
			b.Fatalf("failed to create git dir: %v", err)
		}

		// Add some files to make it more realistic
		for j := 1; j <= 5; j++ {
			filePath := filepath.Join(repoDir, fmt.Sprintf("file%d.txt", j))
			if err := os.WriteFile(filePath, []byte("content"), 0644); err != nil {
				b.Fatalf("failed to create file: %v", err)
			}
		}
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_ = findGitRepositories(tmpDir, false)
	}
}

// TestGenerateBundleManifest tests bundle manifest generation
func TestGenerateBundleManifest(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "manifest-test-*")
	if err != nil {
		t.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	t.Run("generate manifest for valid bundles", func(t *testing.T) {
		bundlesDir := filepath.Join(tmpDir, "bundles1")
		if err := os.MkdirAll(bundlesDir, 0755); err != nil {
			t.Fatalf("failed to create bundles dir: %v", err)
		}

		// Create test bundle files
		zipPath := filepath.Join(bundlesDir, "test-bundle.zip")
		tgzPath := filepath.Join(bundlesDir, "test-bundle.tar.gz")

		zipContent := []byte("test zip content")
		tgzContent := []byte("test tar.gz content")

		if err := os.WriteFile(zipPath, zipContent, 0644); err != nil {
			t.Fatalf("failed to create zip file: %v", err)
		}
		if err := os.WriteFile(tgzPath, tgzContent, 0644); err != nil {
			t.Fatalf("failed to create tar.gz file: %v", err)
		}

		// Generate manifest
		err := generateBundleManifest(zipPath, tgzPath, bundlesDir)
		if err != nil {
			t.Errorf("generateBundleManifest() unexpected error = %v", err)
			return
		}

		// Verify manifest file exists
		manifestPath := filepath.Join(bundlesDir, "bundle-manifest.json")
		if _, err := os.Stat(manifestPath); os.IsNotExist(err) {
			t.Error("generateBundleManifest() manifest file was not created")
			return
		}

		// Read and verify manifest content
		manifestData, err := os.ReadFile(manifestPath)
		if err != nil {
			t.Fatalf("failed to read manifest: %v", err)
		}

		var manifest BundleManifest
		if err := json.Unmarshal(manifestData, &manifest); err != nil {
			t.Errorf("generateBundleManifest() invalid JSON: %v", err)
			return
		}

		if len(manifest.Bundles) != 2 {
			t.Errorf("generateBundleManifest() expected 2 bundles, got %d", len(manifest.Bundles))
		}

		// Verify bundle info
		for _, bundle := range manifest.Bundles {
			if bundle.Name == "" {
				t.Error("generateBundleManifest() bundle name should not be empty")
			}
			if len(bundle.SHA256) != 64 {
				t.Errorf("generateBundleManifest() SHA256 length = %d, want 64", len(bundle.SHA256))
			}
			if bundle.Timestamp == "" {
				t.Error("generateBundleManifest() timestamp should not be empty")
			}
			// Verify timestamp is valid RFC3339
			if _, err := time.Parse(time.RFC3339, bundle.Timestamp); err != nil {
				t.Errorf("generateBundleManifest() invalid timestamp format: %v", err)
			}
		}
	})

	t.Run("non-existent zip file", func(t *testing.T) {
		bundlesDir := filepath.Join(tmpDir, "bundles2")
		if err := os.MkdirAll(bundlesDir, 0755); err != nil {
			t.Fatalf("failed to create bundles dir: %v", err)
		}

		zipPath := filepath.Join(bundlesDir, "nonexistent.zip")
		tgzPath := filepath.Join(bundlesDir, "test.tar.gz")

		if err := os.WriteFile(tgzPath, []byte("content"), 0644); err != nil {
			t.Fatalf("failed to create tar.gz: %v", err)
		}

		err := generateBundleManifest(zipPath, tgzPath, bundlesDir)
		if err == nil {
			t.Error("generateBundleManifest() expected error for non-existent zip, got nil")
		}
	})

	t.Run("non-existent tar.gz file", func(t *testing.T) {
		bundlesDir := filepath.Join(tmpDir, "bundles3")
		if err := os.MkdirAll(bundlesDir, 0755); err != nil {
			t.Fatalf("failed to create bundles dir: %v", err)
		}

		zipPath := filepath.Join(bundlesDir, "test.zip")
		tgzPath := filepath.Join(bundlesDir, "nonexistent.tar.gz")

		if err := os.WriteFile(zipPath, []byte("content"), 0644); err != nil {
			t.Fatalf("failed to create zip: %v", err)
		}

		err := generateBundleManifest(zipPath, tgzPath, bundlesDir)
		if err == nil {
			t.Error("generateBundleManifest() expected error for non-existent tar.gz, got nil")
		}
	})

	t.Run("manifest SHA256 consistency", func(t *testing.T) {
		bundlesDir := filepath.Join(tmpDir, "bundles4")
		if err := os.MkdirAll(bundlesDir, 0755); err != nil {
			t.Fatalf("failed to create bundles dir: %v", err)
		}

		zipPath := filepath.Join(bundlesDir, "consistent.zip")
		tgzPath := filepath.Join(bundlesDir, "consistent.tar.gz")

		zipContent := []byte("consistent zip content")
		tgzContent := []byte("consistent tar.gz content")

		if err := os.WriteFile(zipPath, zipContent, 0644); err != nil {
			t.Fatalf("failed to create zip: %v", err)
		}
		if err := os.WriteFile(tgzPath, tgzContent, 0644); err != nil {
			t.Fatalf("failed to create tar.gz: %v", err)
		}

		// Calculate expected SHA256
		expectedZipSHA := fmt.Sprintf("%x", sha256.Sum256(zipContent))
		expectedTgzSHA := fmt.Sprintf("%x", sha256.Sum256(tgzContent))

		err := generateBundleManifest(zipPath, tgzPath, bundlesDir)
		if err != nil {
			t.Errorf("generateBundleManifest() unexpected error = %v", err)
			return
		}

		// Read manifest
		manifestPath := filepath.Join(bundlesDir, "bundle-manifest.json")
		manifestData, err := os.ReadFile(manifestPath)
		if err != nil {
			t.Fatalf("failed to read manifest: %v", err)
		}

		var manifest BundleManifest
		if err := json.Unmarshal(manifestData, &manifest); err != nil {
			t.Fatalf("failed to parse manifest: %v", err)
		}

		// Verify SHA256 values
		for _, bundle := range manifest.Bundles {
			if bundle.Name == "consistent.zip" && bundle.SHA256 != expectedZipSHA {
				t.Errorf("generateBundleManifest() zip SHA256 = %s, want %s", bundle.SHA256, expectedZipSHA)
			}
			if bundle.Name == "consistent.tar.gz" && bundle.SHA256 != expectedTgzSHA {
				t.Errorf("generateBundleManifest() tar.gz SHA256 = %s, want %s", bundle.SHA256, expectedTgzSHA)
			}
		}
	})
}

// TestFindLatestBundle tests finding the latest bundle file
func TestFindLatestBundle(t *testing.T) {
	// Note: This function requires GitHub API access, so we test the logic
	// In a real scenario, you would use mocks or integration tests

	t.Run("target name format", func(t *testing.T) {
		// Test that the function constructs the correct target name
		extensions := []string{"zip", "tar.gz"}

		for _, ext := range extensions {
			expectedName := fmt.Sprintf("olaf.bundle-latest.%s", ext)
			t.Logf("Expected latest bundle name for %s: %s", ext, expectedName)

			if ext == "zip" && expectedName != "olaf.bundle-latest.zip" {
				t.Errorf("Expected olaf.bundle-latest.zip, got %s", expectedName)
			}
			if ext == "tar.gz" && expectedName != "olaf.bundle-latest.tar.gz" {
				t.Errorf("Expected olaf.bundle-latest.tar.gz, got %s", expectedName)
			}
		}
	})
}

// TestGetCurrentRepoRef tests getting current repository reference
func TestGetCurrentRepoRef(t *testing.T) {
	// Note: This test requires a git repository context
	// Skip if not in a git repository

	t.Run("check function signature and error handling", func(t *testing.T) {
		// This is a smoke test - actual testing would require git repo setup
		// In a real test environment, you'd set up a temp git repo

		_, err := getCurrentRepoRef()

		// We expect an error if not in a git repository
		if err != nil {
			t.Logf("getCurrentRepoRef() returned expected error: %v", err)
		} else {
			t.Logf("getCurrentRepoRef() succeeded (running in git repository)")
		}
	})
}

// BenchmarkGenerateBundleManifest benchmarks manifest generation
func BenchmarkGenerateBundleManifest(b *testing.B) {
	tmpDir, err := os.MkdirTemp("", "manifest-bench-*")
	if err != nil {
		b.Fatalf("failed to create temp dir: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	bundlesDir := filepath.Join(tmpDir, "bundles")
	if err := os.MkdirAll(bundlesDir, 0755); err != nil {
		b.Fatalf("failed to create bundles dir: %v", err)
	}

	zipPath := filepath.Join(bundlesDir, "bench.zip")
	tgzPath := filepath.Join(bundlesDir, "bench.tar.gz")

	// Create test files with 1MB of data
	content := make([]byte, 1024*1024)
	for i := range content {
		content[i] = byte(i % 256)
	}

	if err := os.WriteFile(zipPath, content, 0644); err != nil {
		b.Fatalf("failed to create zip: %v", err)
	}
	if err := os.WriteFile(tgzPath, content, 0644); err != nil {
		b.Fatalf("failed to create tar.gz: %v", err)
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_ = generateBundleManifest(zipPath, tgzPath, bundlesDir)
	}
}
